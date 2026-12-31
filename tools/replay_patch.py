"""Replay xdelta to stdout and compare every decoded byte to the built disc."""
from pathlib import Path
import argparse
import hashlib
import subprocess


def replay(exe, source, patch, built):
    digest = hashlib.sha256()
    count = 0
    cmd = [exe, "-d", "-c", "-s", source, patch]
    with built.open("rb") as reference, subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            while chunk := proc.stdout.read(1024 * 1024):
                if reference.read(len(chunk)) != chunk:
                    raise ValueError(f"Disc mismatch in block at {count:#x}")
                count += len(chunk)
                digest.update(chunk)
            if proc.wait():
                raise subprocess.CalledProcessError(proc.returncode, cmd)
            if reference.read(1) or not count:
                raise ValueError(f"Decoded disc has wrong size ({count})")
        finally:
            if proc.poll() is None:
                proc.kill()
    print(f"Matched {count} bytes, SHA-256 {digest.hexdigest()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ("exe", "source", "patch", "built"):
        parser.add_argument(arg, type=Path)
    replay(**vars(parser.parse_args()))

