#!/usr/bin/env python3

import click
from .ipv6_encoder import IPv6Encoder
from .seed_decoder import SeedDecoder
from .validator import BiDirectionalValidator
from .compressed_encoder import CompressedIPv6Encoder
from .compressed_decoder import CompressedSeedDecoder

@click.group()
def cli():
    """IPv6 to Seed Phrase Bidirectional Mapping Tool"""
    pass

@cli.command()
@click.argument('ipv6')
@click.option('--compressed', '-c', is_flag=True, help='Use compressed encoding')
def encode(ipv6, compressed):
    """Convert IPv6 address to seed phrase"""
    try:
        if compressed:
            encoder = CompressedIPv6Encoder()
            seed_phrase, stats = encoder.compress_ipv6_to_seed_phrase(ipv6)
            click.echo(f"IPv6: {ipv6}")
            click.echo(f"Seed: {seed_phrase}")
            click.echo(f"Words: {stats['words']} (compressed from 12)")
            click.echo(f"Compression: {stats['compression_ratio']:.1%} bits saved")
        else:
            encoder = IPv6Encoder()
            seed_phrase = encoder.encode(ipv6)
            click.echo(f"IPv6: {ipv6}")
            click.echo(f"Seed: {seed_phrase}")
            click.echo(f"Words: 12 (uncompressed)")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.argument('seed_phrase')
@click.option('--compressed', '-c', is_flag=True, help='Use compressed decoding')
def decode(seed_phrase, compressed):
    """Convert seed phrase to IPv6 address"""
    try:
        if compressed:
            decoder = CompressedSeedDecoder()
            ipv6, stats = decoder.decompress_seed_phrase_to_ipv6(seed_phrase)
            click.echo(f"Seed: {seed_phrase}")
            click.echo(f"IPv6: {ipv6}")
            click.echo(f"Segments: {stats['segments_found']}")
        else:
            decoder = SeedDecoder()
            ipv6 = decoder.decode(seed_phrase)
            click.echo(f"Seed: {seed_phrase}")
            click.echo(f"IPv6: {ipv6}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.argument('ipv6')
def verify(ipv6):
    """Verify bidirectional mapping for IPv6 address"""
    validator = BiDirectionalValidator()
    result = validator.encode_and_verify(ipv6)

    if result.get('is_bidirectional'):
        click.echo(f"✓ Bidirectional mapping verified")
        click.echo(f"IPv6: {result['ipv6']}")
        click.echo(f"Seed: {result['seed_phrase']}")
    else:
        click.echo(f"✗ Bidirectional mapping failed")
        if 'error' in result:
            click.echo(f"Error: {result['error']}")

@cli.command()
@click.argument('seed_phrase')
def verify_seed(seed_phrase):
    """Verify bidirectional mapping for seed phrase"""
    validator = BiDirectionalValidator()
    result = validator.decode_and_verify(seed_phrase)

    if result.get('is_bidirectional'):
        click.echo(f"✓ Bidirectional mapping verified")
        click.echo(f"Seed: {result['seed_phrase']}")
        click.echo(f"IPv6: {result['ipv6']}")
    else:
        click.echo(f"✗ Bidirectional mapping failed")
        if 'error' in result:
            click.echo(f"Error: {result['error']}")

@cli.command()
@click.argument('ipv6')
def compress(ipv6):
    """Compare original vs compressed encoding for IPv6 address"""
    try:
        original_encoder = IPv6Encoder()
        compressed_encoder = CompressedIPv6Encoder()

        original_seed = original_encoder.encode(ipv6)
        compressed_seed, stats = compressed_encoder.compress_ipv6_to_seed_phrase(ipv6)

        click.echo(f"IPv6: {ipv6}")
        click.echo(f"")
        click.echo(f"Original  (12 words): {original_seed}")
        click.echo(f"Compressed ({stats['words']:2d} words): {compressed_seed}")
        click.echo(f"")
        click.echo(f"Compression: {stats['compression_ratio']:.1%} bits saved")
        click.echo(f"Word reduction: {12 - stats['words']}/12 words")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

if __name__ == "__main__":
    cli()