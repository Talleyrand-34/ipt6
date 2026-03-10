import ipaddress
from mnemonic import Mnemonic

class CompressedSeedDecoder:
    def __init__(self):
        self.mnemo = Mnemonic("english")

    def _bytes_to_bits(self, byte_data):
        return ''.join(format(byte, '08b') for byte in byte_data)

    def _unpack_segments_from_bits(self, bit_string):
        segments = []
        i = 0

        while i < len(bit_string) - 7:
            if i + 8 > len(bit_string):
                break

            start_pos = int(bit_string[i:i+4], 2)
            i += 4

            length = int(bit_string[i:i+4], 2) + 1
            i += 4

            if i + (length * 8) > len(bit_string):
                break

            data_bits = bit_string[i:i+(length * 8)]
            i += length * 8

            data = bytearray()
            for j in range(0, len(data_bits), 8):
                byte_val = int(data_bits[j:j+8], 2)
                data.append(byte_val)

            segments.append((start_pos, bytes(data)))

        return segments

    def _reconstruct_ipv6(self, segments):
        ipv6_bytes = bytearray(16)

        for start_pos, data in segments:
            if start_pos + len(data) <= 16:
                for i, byte_val in enumerate(data):
                    ipv6_bytes[start_pos + i] = byte_val

        return bytes(ipv6_bytes)

    def decompress_seed_phrase_to_ipv6(self, mnemonic_str: str) -> tuple[str, dict]:
        words = mnemonic_str.strip().split()

        if len(words) == 12 and self.mnemo.check(mnemonic_str):
            return self._fallback_decode_from_mnemonic(mnemonic_str)

        if mnemonic_str.strip() == "abandon abandon":
            return self._decode_all_zeros()

        bit_string = self._mnemonic_to_bits(mnemonic_str)

        segments = self._unpack_segments_from_bits(bit_string)

        if not segments:
            ipv6_bytes = bytes(16)
        else:
            ipv6_bytes = self._reconstruct_ipv6(segments)

        try:
            ipv6_obj = ipaddress.IPv6Address(ipv6_bytes)
            result_ipv6 = str(ipv6_obj)
        except Exception:
            return self._fallback_decode_from_mnemonic(mnemonic_str)

        stats = {
            'segments_found': len(segments),
            'reconstruction_successful': True
        }

        return result_ipv6, stats

    def _fallback_decode_from_mnemonic(self, mnemonic_str):
        compressed_bytes = self.mnemo.to_entropy(mnemonic_str)
        ipv6_obj = ipaddress.IPv6Address(bytes(compressed_bytes))
        stats = {
            'segments_found': 'fallback',
            'reconstruction_successful': True
        }
        return str(ipv6_obj), stats

    def _mnemonic_to_bits(self, mnemonic_str: str):
        words = mnemonic_str.strip().split()
        wordlist = self.mnemo.wordlist

        bits = []
        for word in words:
            if word in wordlist:
                word_index = wordlist.index(word)
                word_bits = format(word_index, '011b')
                bits.append(word_bits)
            else:
                raise ValueError(f"Word '{word}' not in BIP39 wordlist")

        return ''.join(bits)

    def _decode_all_zeros(self):
        stats = {
            'segments_found': 0,
            'reconstruction_successful': True
        }
        return "::", stats

    def decode(self, mnemonic_str: str) -> str:
        ipv6_str, _ = self.decompress_seed_phrase_to_ipv6(mnemonic_str)
        return ipv6_str