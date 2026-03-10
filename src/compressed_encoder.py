import ipaddress
from mnemonic import Mnemonic

class CompressedIPv6Encoder:
    def __init__(self):
        self.mnemo = Mnemonic("english")

    def _find_segments(self, ipv6_bytes):
        segments = []
        i = 0

        while i < 16:
            if ipv6_bytes[i] != 0:
                start = i
                while i < 16 and ipv6_bytes[i] != 0:
                    i += 1
                segments.append((start, ipv6_bytes[start:i]))
            else:
                i += 1

        return segments

    def _pack_segments_to_bits(self, segments):
        bits = []

        for start_pos, data in segments:
            length = len(data)

            start_bits = format(start_pos, '04b')
            length_bits = format(length - 1, '04b')
            data_bits = ''.join(format(byte, '08b') for byte in data)

            bits.extend(start_bits + length_bits + data_bits)

        return ''.join(bits)

    def _bits_to_bytes(self, bit_string):
        while len(bit_string) % 8 != 0:
            bit_string += '0'

        byte_array = bytearray()
        for i in range(0, len(bit_string), 8):
            byte_val = int(bit_string[i:i+8], 2)
            byte_array.append(byte_val)

        return bytes(byte_array)

    def compress_ipv6_to_seed_phrase(self, ipv6_str: str) -> tuple[str, dict]:
        try:
            ipv6_obj = ipaddress.IPv6Address(ipv6_str)
        except ipaddress.AddressValueError as e:
            raise ValueError(f"Invalid IPv6 address: {e}")

        ipv6_bytes = ipv6_obj.packed

        segments = self._find_segments(ipv6_bytes)

        if not segments:
            return self._encode_all_zeros()

        bit_string = self._pack_segments_to_bits(segments)

        words_needed = (len(bit_string) + 10) // 11

        if words_needed >= 12:
            return self._fallback_encode(ipv6_bytes)

        mnemonic = self._bits_to_mnemonic(bit_string)

        actual_words = len(mnemonic.split())
        stats = {
            'original_bits': 128,
            'compressed_bits': len(bit_string),
            'segments': len(segments),
            'compression_ratio': (128 - len(bit_string)) / 128,
            'words': actual_words
        }

        return mnemonic, stats

    def _bits_to_mnemonic(self, bit_string):
        words = []
        wordlist = self.mnemo.wordlist

        for i in range(0, len(bit_string), 11):
            chunk = bit_string[i:i+11]
            if len(chunk) < 11:
                chunk = chunk.ljust(11, '0')
            word_index = int(chunk, 2)
            if word_index < len(wordlist):
                words.append(wordlist[word_index])

        return ' '.join(words)

    def _encode_all_zeros(self):
        # Special case for all-zeros address
        mnemonic = "abandon abandon"  # Use first two words for all zeros
        stats = {
            'original_bits': 128,
            'compressed_bits': 0,
            'segments': 0,
            'compression_ratio': 1.0,  # 100% compression
            'words': 2
        }
        return mnemonic, stats

    def _fallback_encode(self, ipv6_bytes):
        mnemonic = self.mnemo.to_mnemonic(ipv6_bytes)
        stats = {
            'original_bits': 128,
            'compressed_bits': 128,
            'segments': 'fallback',
            'compression_ratio': 0.0,
            'words': 12
        }
        return mnemonic, stats

    def encode(self, ipv6_str: str) -> str:
        mnemonic, _ = self.compress_ipv6_to_seed_phrase(ipv6_str)
        return mnemonic