# raid-calc

RAID usable-capacity calculator: given a disk count and per-disk size, it
reports usable capacity, storage efficiency, parity/mirror overhead and how
many disk failures each RAID level tolerates. Handy when sizing a NAS or a
storage VPS before buying disks.

Zero dependencies, Python 3.8+.

## Install

```bash
git clone https://github.com/heyzcx/raid-calc.git
cd raid-calc
```

No install step — run the script directly.

## Usage

```bash
python3 raid_calc.py --disks 4 --size 4TB
python3 raid_calc.py --disks 6 --size 2TiB --level 5 --level 6
```

- `--disks` — number of identical disks (required)
- `--size` — size of one disk: `4TB`, `2TiB`, `500GB`, or a plain byte count.
  Decimal (`TB`) and binary (`TiB`) units are both accepted, and results are
  shown in both so vendor labels and OS numbers line up.
- `--level` — only show this level (`0`, `1`, `5`, `6`, `10`); repeatable.

Levels the disk count cannot support are omitted (RAID 5 needs 3+ disks,
RAID 6 and 10 need 4+, RAID 10 needs an even count).

## Example

```text
$ python3 raid_calc.py --disks 4 --size 4TB
4 x 4.00 TB (3.64 TiB)  raw 16.00 TB (14.55 TiB)
RAID    usable                     efficiency  overhead                   failures tolerated
0       16.00 TB (14.55 TiB)       100.0%      0 B                        0
1       4.00 TB (3.64 TiB)         25.0%       12.00 TB (10.91 TiB)       3
5       12.00 TB (10.91 TiB)       75.0%       4.00 TB (3.64 TiB)         1
6       8.00 TB (7.28 TiB)         50.0%       8.00 TB (7.28 TiB)         2
10      8.00 TB (7.28 TiB)         50.0%       8.00 TB (7.28 TiB)         1 (1 per mirror pair)
```

## Tests

```bash
python3 -m unittest discover -s tests
```

## Notes

- Assumes identical disks; with mixed sizes, real arrays use the smallest
  disk's capacity per member.
- RAID is not a backup: it tolerates disk failure, not deletion, corruption
  or a dead controller.
