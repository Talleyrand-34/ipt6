#!/usr/bin/env python3

import unittest
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ipv6_encoder import IPv6Encoder
from src.seed_decoder import SeedDecoder
from src.compressed_encoder import CompressedIPv6Encoder
from src.compressed_decoder import CompressedSeedDecoder
from src.validator import BiDirectionalValidator


class TestTraditionalEncoding(unittest.TestCase):
    def setUp(self):
        self.encoder = IPv6Encoder()
        self.decoder = SeedDecoder()

    def test_basic_addresses(self):
        """Test basic IPv6 address encoding and decoding"""
        test_cases = [
            "::1",
            "2001:db8::1",
            "fe80::1",
            "2001:4860:4860::8888",
            "::"
        ]

        for ipv6 in test_cases:
            with self.subTest(ipv6=ipv6):
                # Encode
                seed = self.encoder.encode(ipv6)
                self.assertIsInstance(seed, str)
                self.assertEqual(len(seed.split()), 12, f"Should always generate 12 words for {ipv6}")

                # Decode
                recovered = self.decoder.decode(seed)
                self.assertEqual(recovered, ipv6, f"Failed roundtrip for {ipv6}")

    def test_edge_cases(self):
        """Test edge case IPv6 addresses"""
        test_cases = [
            ("ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff", "ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff"),
            ("0000:0000:0000:0000:0000:0000:0000:0000", "::"),  # Gets normalized
            ("2001:db8:85a3::8a2e:370:7334", "2001:db8:85a3::8a2e:370:7334")
        ]

        for ipv6_input, ipv6_expected in test_cases:
            with self.subTest(ipv6=ipv6_input):
                seed = self.encoder.encode(ipv6_input)
                recovered = self.decoder.decode(seed)
                self.assertEqual(recovered, ipv6_expected)

    def test_invalid_input(self):
        """Test invalid input handling"""
        with self.assertRaises(ValueError):
            self.encoder.encode("invalid-ipv6")

        with self.assertRaises(ValueError):
            self.decoder.decode("invalid mnemonic words here")


class TestCompressedEncoding(unittest.TestCase):
    def setUp(self):
        self.encoder = CompressedIPv6Encoder()
        self.decoder = CompressedSeedDecoder()

    def test_high_compression_addresses(self):
        """Test addresses that should compress well"""
        test_cases = [
            ("::1", 2),          # Should compress to ~2 words
            ("fe80::1", 4),      # Should compress to ~4 words
            ("fc00::", 2),       # Should compress to ~2 words
            ("::", 2)            # Should compress to ~2 words
        ]

        for ipv6, expected_max_words in test_cases:
            with self.subTest(ipv6=ipv6):
                seed, stats = self.encoder.compress_ipv6_to_seed_phrase(ipv6)

                # Check compression worked
                self.assertLessEqual(stats['words'], expected_max_words,
                                   f"{ipv6} should compress to ≤{expected_max_words} words, got {stats['words']}")
                self.assertGreater(stats['compression_ratio'], 0.5,
                                 f"{ipv6} should have >50% compression")

                # Test bidirectional
                recovered, _ = self.decoder.decompress_seed_phrase_to_ipv6(seed)
                self.assertEqual(recovered, ipv6, f"Failed roundtrip for {ipv6}")

    def test_medium_compression_addresses(self):
        """Test addresses with moderate compression"""
        test_cases = [
            "2001:db8::1",
            "2001:4860:4860::8888",
            "ff02::1"
        ]

        for ipv6 in test_cases:
            with self.subTest(ipv6=ipv6):
                seed, stats = self.encoder.compress_ipv6_to_seed_phrase(ipv6)

                # Should still get some compression
                self.assertLess(stats['words'], 12, f"{ipv6} should compress below 12 words")
                self.assertGreater(stats['compression_ratio'], 0, f"{ipv6} should have some compression")

                # Test bidirectional
                recovered, _ = self.decoder.decompress_seed_phrase_to_ipv6(seed)
                self.assertEqual(recovered, ipv6)

    def test_fallback_behavior(self):
        """Test that dense addresses fall back to traditional encoding"""
        dense_address = "ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff"

        seed, stats = self.encoder.compress_ipv6_to_seed_phrase(dense_address)

        # Should fallback to 12 words
        self.assertEqual(stats['words'], 12, "Dense address should fallback to 12 words")
        self.assertEqual(stats['compression_ratio'], 0.0, "Fallback should have 0% compression")

        # Test bidirectional
        recovered, _ = self.decoder.decompress_seed_phrase_to_ipv6(seed)
        self.assertEqual(recovered, dense_address)

    def test_compression_vs_traditional(self):
        """Compare compressed vs traditional for various addresses"""
        traditional_encoder = IPv6Encoder()

        test_addresses = ["::1", "fe80::1", "2001:db8::1", "2001:4860:4860::8888"]

        for ipv6 in test_addresses:
            with self.subTest(ipv6=ipv6):
                # Traditional
                traditional_seed = traditional_encoder.encode(ipv6)
                traditional_words = len(traditional_seed.split())

                # Compressed
                compressed_seed, stats = self.encoder.compress_ipv6_to_seed_phrase(ipv6)
                compressed_words = stats['words']

                # Compressed should be same or better
                self.assertLessEqual(compressed_words, traditional_words,
                                   f"Compressed should not use more words than traditional for {ipv6}")


class TestBidirectionalValidation(unittest.TestCase):
    def setUp(self):
        self.validator = BiDirectionalValidator()

    def test_traditional_validation(self):
        """Test bidirectional validation for traditional encoding"""
        test_addresses = [
            "::1",
            "2001:db8::1",
            "fe80::1",
            "2001:4860:4860::8888",
            "ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff"
        ]

        for ipv6 in test_addresses:
            with self.subTest(ipv6=ipv6):
                result = self.validator.encode_and_verify(ipv6)
                self.assertTrue(result['is_bidirectional'], f"Traditional encoding failed for {ipv6}")

                # Test reverse validation
                seed_result = self.validator.decode_and_verify(result['seed_phrase'])
                self.assertTrue(seed_result['is_bidirectional'], f"Seed validation failed for {ipv6}")


class TestComprehensiveRoundTrip(unittest.TestCase):
    """Comprehensive tests to ensure no data loss"""

    def test_random_ipv6_addresses(self):
        """Test with systematically generated IPv6 addresses"""
        import ipaddress

        encoder = CompressedIPv6Encoder()
        decoder = CompressedSeedDecoder()

        # Test various patterns
        test_patterns = [
            # Sparse patterns (should compress well)
            [0x20, 0x01, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
            [0xfe, 0x80, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
            [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],

            # Denser patterns
            [0x20, 0x01, 0x48, 0x60, 0x48, 0x60, 0, 0, 0, 0, 0, 0, 0x88, 0x88, 0, 0],
            [0x20, 0x01, 0x0d, 0xb8, 0x85, 0xa3, 0, 0, 0x8a, 0x2e, 0x03, 0x70, 0x73, 0x34, 0, 0],

            # Edge cases
            [0xff] * 16,  # All 1s
            [0x00] * 16,  # All 0s
        ]

        for pattern in test_patterns:
            ipv6_bytes = bytes(pattern)
            ipv6_str = str(ipaddress.IPv6Address(ipv6_bytes))

            with self.subTest(ipv6=ipv6_str):
                # Encode
                seed, stats = encoder.compress_ipv6_to_seed_phrase(ipv6_str)

                # Decode
                recovered, _ = decoder.decompress_seed_phrase_to_ipv6(seed)

                # Verify exact match
                self.assertEqual(recovered, ipv6_str, f"Roundtrip failed for {ipv6_str}")

    def test_word_boundary_cases(self):
        """Test addresses that might cause word boundary issues"""
        encoder = CompressedIPv6Encoder()
        decoder = CompressedSeedDecoder()

        # Test addresses with exactly 11, 22, 33 bits of data
        test_cases = [
            "::1",                    # 16 bits -> 2 words
            "::ffff",                 # 32 bits -> 3 words
            "fe80::1",                # ~40 bits -> 4 words
            "2001:db8::1",            # ~56 bits -> 6 words
        ]

        for ipv6 in test_cases:
            with self.subTest(ipv6=ipv6):
                seed, _ = encoder.compress_ipv6_to_seed_phrase(ipv6)
                recovered, _ = decoder.decompress_seed_phrase_to_ipv6(seed)
                self.assertEqual(recovered, ipv6)


def run_comprehensive_tests():
    """Run all tests and print summary"""
    # Create test suite
    suite = unittest.TestSuite()

    # Add all test classes
    test_classes = [
        TestTraditionalEncoding,
        TestCompressedEncoding,
        TestBidirectionalValidation,
        TestComprehensiveRoundTrip
    ]

    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Print summary
    print(f"\n" + "="*60)
    print(f"TEST SUMMARY")
    print(f"="*60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Success rate: {((result.testsRun - len(result.failures) - len(result.errors)) / result.testsRun * 100):.1f}%")

    if result.failures:
        print(f"\nFAILURES:")
        for test, traceback in result.failures:
            print(f"- {test}")

    if result.errors:
        print(f"\nERRORS:")
        for test, traceback in result.errors:
            print(f"- {test}")

    return len(result.failures) == 0 and len(result.errors) == 0


if __name__ == "__main__":
    success = run_comprehensive_tests()
    sys.exit(0 if success else 1)