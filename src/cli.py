#!/usr/bin/env python3

import click
from .ipv6_encoder import IPv6Encoder
from .seed_decoder import SeedDecoder
from .validator import BiDirectionalValidator

@click.group()
def cli():
    """IPv6 to Seed Phrase Bidirectional Mapping Tool"""
    pass

@cli.command()
@click.argument('ipv6')
def encode(ipv6):
    """Convert IPv6 address to seed phrase"""
    try:
        encoder = IPv6Encoder()
        seed_phrase = encoder.encode(ipv6)
        click.echo(f"IPv6: {ipv6}")
        click.echo(f"Seed: {seed_phrase}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)

@cli.command()
@click.argument('seed_phrase')
def decode(seed_phrase):
    """Convert seed phrase to IPv6 address"""
    try:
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

if __name__ == "__main__":
    cli()