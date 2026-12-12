#!/usr/bin/env python3
"""Extract guest loading vs. Monte Carlo step from an AMS GCMC ams.log.

AMS writes one line per GCMC step, for example
    <date> <time>   Inserted: 3, Acceptance:  12.5%
This script turns those lines into a CSV with the number of guest molecules per
simulation cell and, if molar masses are given, the loading in wt% and mol/kg.

    python gcmc_loading_from_log.py NAME.results/ams.log
    python gcmc_loading_from_log.py ams.log --preloaded 2 --guest-mass 44.01 --host-mass 1664 -o loading.csv

--preloaded    molecules already in the cell at the start (added to "Inserted")
--guest-mass   molar mass of the guest, g/mol
--host-mass    molar mass of the host per simulation cell, g/mol

The summary printed at the end (mean over the second half of the run) is only a
quick look. Before reporting a loading, discard the equilibration period properly
and estimate the uncertainty from the autocorrelation of the data.
"""
import argparse
import csv
import re
import sys

LINE = re.compile(r"Inserted:\s*(-?\d+)(?:,\s*Acceptance:\s*([\d.]+)%)?")


def parse(path):
    """Return a list of (inserted, acceptance_pct or None), one per GCMC step."""
    rows = []
    with open(path, errors="replace") as f:
        for line in f:
            m = LINE.search(line)
            if m:
                rows.append((int(m.group(1)), float(m.group(2)) if m.group(2) else None))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log", help="path to ams.log of a GCMC job")
    ap.add_argument("-o", "--out", help="output CSV (default: print to screen)")
    ap.add_argument("--preloaded", type=int, default=0)
    ap.add_argument("--guest-mass", type=float)
    ap.add_argument("--host-mass", type=float)
    args = ap.parse_args()

    rows = parse(args.log)
    if not rows:
        sys.exit('no "Inserted:" lines found - is this the ams.log of a GCMC job?')

    with_mass = bool(args.guest_mass and args.host_mass)
    header = ["step", "inserted", "n_per_cell", "acceptance_pct"]
    if with_mass:
        header += ["wt_pct", "mol_per_kg"]

    out = open(args.out, "w", newline="") if args.out else sys.stdout
    writer = csv.writer(out)
    writer.writerow(header)
    n_values = []
    for step, (inserted, acc) in enumerate(rows, start=1):
        n = inserted + args.preloaded
        n_values.append(n)
        row = [step, inserted, n, "" if acc is None else acc]
        if with_mass:
            wt = 100 * n * args.guest_mass / (n * args.guest_mass + args.host_mass)
            row += [round(wt, 4), round(1000 * n / args.host_mass, 5)]
        writer.writerow(row)
    if args.out:
        out.close()

    half = n_values[len(n_values) // 2:]
    print(f"{len(n_values)} steps; final n = {n_values[-1]}; "
          f"mean n over second half = {sum(half) / len(half):.2f}", file=sys.stderr)


if __name__ == "__main__":
    main()
