import hashlib
import ipaddress
from mnemonic import Mnemonic

class IPv6Encoder:
    def __init__(self):
        self.mnemo = Mnemonic("english")

    def ipv6_to_seed_phrase(self, ipv6_str: str) -> str:
        try:
            ipv6_obj = ipaddress.IPv6Address(ipv6_str)
        except ipaddress.AddressValueError as e:
            raise ValueError(f"Invalid IPv6 address: {e}")

        ipv6_bytes = ipv6_obj.packed

        mnemonic = self.mnemo.to_mnemonic(ipv6_bytes)

        return mnemonic

    def encode(self, ipv6_str: str) -> str:
        return self.ipv6_to_seed_phrase(ipv6_str)