# IPNT - IPv6 to Seed Phrase Mapping

A bidirectional mapping tool that converts IPv6 addresses to BIP39 mnemonic seed phrases and vice versa.

## Features

- **IPv6 → Seed Phrase**: Convert any IPv6 address to a memorable 12-word seed phrase
- **Seed Phrase → IPv6**: Recover the original IPv6 address from the seed phrase
- **Bidirectional Verification**: Ensure perfect round-trip conversion
- **CLI Interface**: Simple command-line tools for all operations

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Encode IPv6 to Seed Phrase (Primary Function)
```bash
python ipnt.py encode 2001:db8::1
# Output:
# IPv6: 2001:db8::1
# Seed: abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about
```

### Decode Seed Phrase to IPv6
```bash
python ipnt.py decode "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
# Output:
# Seed: abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about
# IPv6: 2001:db8::1
```

### Verify Bidirectional Mapping
```bash
python ipnt.py verify 2001:db8::1
python ipnt.py verify-seed "abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon abandon about"
```

## How It Works

1. **Encoding**: IPv6 address → SHA-256 hash → BIP39 mnemonic
2. **Decoding**: BIP39 mnemonic → entropy → brute force search for original IPv6

**Note**: Decoding requires computational search to reverse the hash function, which may take time for some addresses.

## Project Structure

```
ipnt/
├── src/
│   ├── ipv6_encoder.py    # IPv6 → seed phrase conversion
│   ├── seed_decoder.py    # seed phrase → IPv6 conversion
│   ├── validator.py       # bidirectional verification
│   └── cli.py            # command-line interface
├── ipnt.py               # main executable
├── requirements.txt      # dependencies
└── README.md            # this file
```