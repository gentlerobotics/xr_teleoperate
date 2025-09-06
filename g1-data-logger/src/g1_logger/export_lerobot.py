"""Stub exporter: MCAP -> LeRobot-style Parquet + MP4.

Usage:
  python -m g1_logger.export_lerobot --input /path/to/lowdim.mcap --videos /path/to/videos --out /path/to/exports/lerobot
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
    print("[export_lerobot] stub: would read", args.input, "and videos from", args.videos)


if __name__ == "__main__":
    main()


