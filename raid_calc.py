#!/usr/bin/env python3
"""RAID usable-capacity calculator.

Given a disk count and per-disk size, report usable capacity, storage
efficiency, parity/mirror overhead and how many disk failures each
RAID level tolerates. Zero dependencies; Python 3.8+.
"""
import argparse
import sys

UNITS = {"B": 1, "KB": 10**3, "MB": 10**6, "GB": 10**9, "TB": 10**12,
         "KiB": 1024, "MiB": 1024**2, "GiB": 1024**3, "TiB": 1024**4}


def parse_size(text):
    """Parse sizes like '4TB', '2TiB', '500GB' or a plain byte count."""
    text = text.strip()
    for unit in sorted(UNITS, key=len, reverse=True):
        if text.lower().endswith(unit.lower()):
            number = text[: -len(unit)].strip()
            try:
                return float(number) * UNITS[unit]
            except ValueError:
                break
    try:
        return float(text)
    except ValueError:
        raise argparse.ArgumentTypeError(
            "invalid size %r (examples: 4TB, 2TiB, 500GB)" % text)


def human(nbytes):
    """Format bytes in both decimal (TB) and binary (TiB) units."""
    for unit in ("TB", "GB", "MB", "KB"):
        if abs(nbytes) >= UNITS[unit]:
            dec = "%.2f %s" % (nbytes / UNITS[unit], unit)
            break
    else:
        dec = "%d B" % nbytes
    for unit in ("TiB", "GiB", "MiB", "KiB"):
        if abs(nbytes) >= UNITS[unit]:
            return "%s (%.2f %s)" % (dec, nbytes / UNITS[unit], unit)
    return dec


def raid_levels(disks):
    """Return {level: (usable_disks, failures_tolerated, min_disks)}.

    usable_disks is how many disks' worth of capacity you actually get.
    Levels the disk count cannot support are omitted.
    """
    levels = {}
    if disks >= 1:
        levels["0"] = (disks, 0, 1)          # stripe, no redundancy
    if disks >= 2:
        levels["1"] = (1, disks - 1, 2)      # mirror (all copies)
    if disks >= 3:
        levels["5"] = (disks - 1, 1, 3)      # single parity
    if disks >= 4:
        levels["6"] = (disks - 2, 2, 4)      # double parity
    if disks >= 4 and disks % 2 == 0:
        levels["10"] = (disks // 2, 1, 4)    # mirrored stripes
    return levels


def compare(disks, disk_bytes, only=None):
    rows = []
    for level, (usable_disks, tolerated, _min) in raid_levels(disks).items():
        if only and level not in only:
            continue
        usable = usable_disks * disk_bytes
        rows.append({
            "level": level,
            "usable_bytes": usable,
            "efficiency": usable_disks / disks,
            "overhead_bytes": disks * disk_bytes - usable,
            "tolerated": tolerated,
        })
    return rows


def main(argv=None):
    p = argparse.ArgumentParser(
        description="RAID usable capacity, efficiency and fault tolerance.")
    p.add_argument("--disks", type=int, required=True,
                   help="number of identical disks")
    p.add_argument("--size", type=parse_size, required=True,
                   help="size of one disk, e.g. 4TB or 2TiB")
    p.add_argument("--level", action="append",
                   choices=["0", "1", "5", "6", "10"],
                   help="only show this level (repeatable)")
    args = p.parse_args(argv)
    if args.disks < 1:
        p.error("--disks must be at least 1")
    if args.size <= 0:
        p.error("--size must be positive")

    rows = compare(args.disks, args.size, set(args.level) if args.level else None)
    if not rows:
        print("No requested RAID level works with %d disk(s)." % args.disks,
              file=sys.stderr)
        return 1

    raw = args.disks * args.size
    print("%d x %s  raw %s" % (args.disks, human(args.size), human(raw)))
    print("%-7s %-26s %-11s %-26s %s" % (
        "RAID", "usable", "efficiency", "overhead", "failures tolerated"))
    for r in rows:
        note = ""
        if r["level"] == "10":
            note = " (1 per mirror pair)"
        print("%-7s %-26s %-11s %-26s %d%s" % (
            r["level"], human(r["usable_bytes"]),
            "%.1f%%" % (r["efficiency"] * 100),
            human(r["overhead_bytes"]), r["tolerated"], note))
    return 0


if __name__ == "__main__":
    sys.exit(main())
