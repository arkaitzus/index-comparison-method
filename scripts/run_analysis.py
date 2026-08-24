#!/usr/bin/env python3
"""CLI entry point: run the full IPCM analysis from a config file.

Usage:
    python scripts/run_analysis.py --config config/indices.yaml

No install step needed -- this adds src/ to the path itself, so cloning
the repo and running this script directly (from the command line, or
hitting Run in Spyder) is enough.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from ipcm.pipeline import run


def main():
    parser = argparse.ArgumentParser(description="Run the IPCM analysis pipeline.")
    parser.add_argument(
        "--config",
        type=Path,
        default=Path(__file__).resolve().parent.parent / "config" / "indices.yaml",
        help="Path to the YAML config listing indices, file paths, and dimensions.",
    )
    args = parser.parse_args()
    run(args.config)


if __name__ == "__main__":
    main()
