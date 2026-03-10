import hashlib
import ipaddress
from mnemonic import Mnemonic

class SeedDecoder:
    def __init__(self):
        self.mnemo = Mnemonic("english")

    def seed_phrase_to_ipv6(self, mnemonic_str: str) -> str:
        if not self.mnemo.check(mnemonic_str):
            raise ValueError("Invalid mnemonic seed phrase")

        ipv6_bytes = self.mnemo.to_entropy(mnemonic_str)

        ipv6_obj = ipaddress.IPv6Address(bytes(ipv6_bytes))
        return str(ipv6_obj)

    def decode(self, mnemonic_str: str) -> str:
        return self.seed_phrase_to_ipv6(mnemonic_str)