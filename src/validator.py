from .ipv6_encoder import IPv6Encoder
from .seed_decoder import SeedDecoder

class BiDirectionalValidator:
    def __init__(self):
        self.encoder = IPv6Encoder()
        self.decoder = SeedDecoder()

    def verify_ipv6(self, ipv6_str: str) -> bool:
        try:
            seed_phrase = self.encoder.encode(ipv6_str)
            recovered_ipv6 = self.decoder.decode(seed_phrase)
            return ipv6_str == recovered_ipv6
        except Exception:
            return False

    def verify_seed(self, seed_phrase: str) -> bool:
        try:
            ipv6_str = self.decoder.decode(seed_phrase)
            recovered_seed = self.encoder.encode(ipv6_str)
            return seed_phrase == recovered_seed
        except Exception:
            return False

    def encode_and_verify(self, ipv6_str: str) -> dict:
        try:
            seed_phrase = self.encoder.encode(ipv6_str)
            is_valid = self.verify_ipv6(ipv6_str)
            return {
                'ipv6': ipv6_str,
                'seed_phrase': seed_phrase,
                'is_bidirectional': is_valid
            }
        except Exception as e:
            return {
                'ipv6': ipv6_str,
                'error': str(e),
                'is_bidirectional': False
            }

    def decode_and_verify(self, seed_phrase: str) -> dict:
        try:
            ipv6_str = self.decoder.decode(seed_phrase)
            is_valid = self.verify_seed(seed_phrase)
            return {
                'seed_phrase': seed_phrase,
                'ipv6': ipv6_str,
                'is_bidirectional': is_valid
            }
        except Exception as e:
            return {
                'seed_phrase': seed_phrase,
                'error': str(e),
                'is_bidirectional': False
            }