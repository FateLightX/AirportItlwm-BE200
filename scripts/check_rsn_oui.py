#!/usr/bin/env python3
"""Validate the RSN OUI in an association-request hex dump."""

import argparse
import sys


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("hex", nargs="?", help="hex bytes; stdin when omitted")
    parser.add_argument("--offset", type=lambda value: int(value, 0), default=9,
                        help="first IE offset (default: 9 for assoc request)")
    args = parser.parse_args()
    text = args.hex if args.hex is not None else sys.stdin.read()
    frame = bytes.fromhex(text)

    pos = args.offset
    while pos + 2 <= len(frame):
        eid, length = frame[pos], frame[pos + 1]
        end = pos + 2 + length
        if end > len(frame):
            raise SystemExit(f"truncated IE at offset {pos}")
        if eid == 0x30:
            if length < 5:
                raise SystemExit(f"short RSN IE at offset {pos}")
            oui = frame[pos + 4:pos + 7]
            if oui != b"\x00\x0f\xac":
                raise SystemExit(
                    f"bad RSN OUI at offset {pos}: {oui.hex()} "
                    "(expected 000fac)")
            print(f"RSN OUI OK: offset={pos} oui={oui.hex()} length={length}")
            return
        pos = end
    raise SystemExit("RSN IE not found")


if __name__ == "__main__":
    main()
