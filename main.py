"""Calculate and verify SHA-256 or SHA-512 file checksums."""

import argparse
import hashlib
import hmac
import os
import sys


def checksum(path, algorithm):
    digest = hashlib.new(algorithm)
    with open(path, "rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def hash_files(paths, algorithm):
    failures = 0
    for path in paths:
        try:
            print(f"{checksum(path, algorithm)}  {path}")
        except OSError as error:
            print(f"hashsum: {path}: {error}", file=sys.stderr)
            failures += 1
    return 1 if failures else 0


def verify_manifest(manifest, algorithm):
    expected_length = hashlib.new(algorithm).digest_size * 2
    failures = 0
    checked = 0
    base = os.path.dirname(os.path.abspath(manifest))
    try:
        with open(manifest, encoding="utf-8-sig") as source:
            for line_number, line in enumerate(source, 1):
                line = line.rstrip("\r\n")
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                parts = line.split(None, 1)
                if len(parts) != 2:
                    print(f"hashsum: {manifest}:{line_number}: expected DIGEST  FILENAME", file=sys.stderr)
                    failures += 1
                    continue
                expected, name = parts
                name = name.lstrip("*")
                if len(expected) != expected_length or any(c not in "0123456789abcdefABCDEF" for c in expected):
                    print(f"hashsum: {manifest}:{line_number}: invalid {algorithm} digest", file=sys.stderr)
                    failures += 1
                    continue
                path = name if os.path.isabs(name) else os.path.join(base, name)
                try:
                    actual = checksum(path, algorithm)
                except OSError as error:
                    print(f"hashsum: {name}: {error}", file=sys.stderr)
                    failures += 1
                    continue
                checked += 1
                if hmac.compare_digest(actual.lower(), expected.lower()):
                    print(f"{name}: OK")
                else:
                    print(f"{name}: FAILED")
                    failures += 1
    except OSError as error:
        print(f"hashsum: {error}", file=sys.stderr)
        return 2
    if checked == 0:
        print("hashsum: manifest contains no valid entries", file=sys.stderr)
        return 2
    return 1 if failures else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-a", "--algorithm", choices=("sha256", "sha512"), default="sha256")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("files", nargs="*", help="files to hash")
    mode.add_argument("--verify", metavar="MANIFEST", help="verify a DIGEST  FILENAME checksum manifest")
    args = parser.parse_args()
    if args.verify:
        return verify_manifest(args.verify, args.algorithm)
    if not args.files:
        parser.error("provide at least one file or use --verify MANIFEST")
    return hash_files(args.files, args.algorithm)


if __name__ == "__main__":
    raise SystemExit(main())
