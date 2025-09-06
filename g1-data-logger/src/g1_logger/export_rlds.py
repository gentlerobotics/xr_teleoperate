"""Stub exporter: MCAP -> RLDS / TFRecords.

Usage:
  python -m g1_logger.export_rlds --input /path/to/lowdim.mcap --videos /path/to/videos --out /path/to/exports/rlds
"""

import argparse
import os


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--videos", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    print("[export_rlds] stub: would read", args.input, "and videos from", args.videos)


if __name__ == "__main__":
    main()


