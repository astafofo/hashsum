# hashsum

A dependency-free command-line tool for calculating and checking SHA-256 or SHA-512 file checksums using streaming reads.

## Features

- Hash multiple files without loading them fully into memory
- Verify a checksum manifest with constant-time digest comparison
- Clear per-file status and non-zero exit status on failures

## Requirements

Python 3.9 or newer.

## Installation

No third-party packages are needed. Run `main.py` with Python.

## Usage

```bash
python main.py report.pdf archive.zip
python main.py --algorithm sha512 report.pdf
python main.py --verify checksums.txt
```

Manifest entries use `DIGEST  FILENAME`, one per line. Relative paths resolve from the manifest's directory; blank lines and `#` comments are ignored.

## Migration note

This replaces the previous `Red-Softwares` project with a file checksum utility. Existing commits remain in history; previous releases, if any, are unchanged.

## Author

Astafofo — [GitHub](https://github.com/astafofo) · [Website](https://astafofo-site.vercel.app)
