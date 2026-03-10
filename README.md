# IPNT - IPv6 to Seed Phrase Mapping

A bidirectional mapping tool that converts IPv6 addresses to BIP39 mnemonic seed phrases and vice versa, with advanced compression for common IPv6 patterns.

## Features

- **IPv6 → Seed Phrase**: Convert any IPv6 address to memorable seed phrases
- **Smart Compression**: Dramatically reduce word count for common IPv6 patterns
- **Seed Phrase → IPv6**: Perfect recovery of original IPv6 address
- **Bidirectional Verification**: Ensure perfect round-trip conversion
- **CLI Interface**: Simple command-line tools for all operations

## Compression Benefits

| IPv6 Address | Original | Compressed | Word Reduction |
|-------------|----------|------------|----------------|
| `::1` | 12 words | **2 words** | 83% fewer |
| `fe80::1` | 12 words | **4 words** | 67% fewer |
| `2001:db8::1` | 12 words | **6 words** | 50% fewer |
| `fc00::` | 12 words | **2 words** | 83% fewer |

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Compressed Encoding (Recommended)
```bash
# Convert IPv6 to compressed seed phrase
python ipnt.py encode ::1 --compressed
# Output:
# IPv6: ::1
# Seed: useless amount
# Words: 2 (compressed from 12)
# Compression: 87.5% bits saved

# Decode back to IPv6
python ipnt.py decode "useless amount" --compressed
# Output:
# Seed: useless amount
# IPv6: ::1
```

### Compare Compression Effectiveness
```bash
python ipnt.py compress 2001:db8::1
# Output:
# IPv6: 2001:db8::1
#
# Original  (12 words): cactus anchor host abandon abandon abandon abandon abandon abandon abandon abandon acquire
# Compressed ( 6 words): add abandon drop impose abandon length
#
# Compression: 56.2% bits saved
# Word reduction: 6/12 words
```

### Traditional Uncompressed Mode
```bash
python ipnt.py encode 2001:db8::1
# Output: 12 words (always)

python ipnt.py decode "cactus anchor host abandon abandon abandon abandon abandon abandon abandon abandon acquire"
# Output: Original IPv6
```

## How It Works

### Compression Algorithm (Recommended)
1. **Segment Analysis**: Identify non-zero byte sequences in IPv6 address
2. **Bit Packing**: Encode `[4-bit position][4-bit length][data bytes]` for each segment
3. **Word Mapping**: Convert bits directly to BIP39 words (11 bits per word)
4. **Fallback**: Use traditional method if compression doesn't save words

### Traditional Method
1. **Direct Mapping**: IPv6 bytes → BIP39 mnemonic entropy (always 12 words)
2. **Perfect Recovery**: No compression overhead, deterministic conversion

### Examples:
- `::1` → 1 segment at position 15 → 16 bits → **2 words**
- `fe80::1` → 2 segments → 40 bits → **4 words**
- Dense addresses → fallback to 12 words for efficiency

## CLI Commands

```bash
python ipnt.py encode <ipv6> [--compressed]    # IPv6 → seed phrase
python ipnt.py decode <seed> [--compressed]    # seed phrase → IPv6
python ipnt.py compress <ipv6>                 # compare both methods
python ipnt.py verify <ipv6>                   # test bidirectional mapping
python ipnt.py verify-seed <seed>              # test reverse mapping
```

## Project Structure

```
ipnt/
├── src/
│   ├── ipv6_encoder.py         # Traditional IPv6 → seed conversion
│   ├── seed_decoder.py         # Traditional seed → IPv6 conversion
│   ├── compressed_encoder.py   # Compressed IPv6 → seed conversion
│   ├── compressed_decoder.py   # Compressed seed → IPv6 conversion
│   ├── validator.py           # Bidirectional verification
│   └── cli.py                 # Command-line interface
├── ipnt.py                    # Main executable
├── requirements.txt           # Dependencies
└── README.md                 # This file
```