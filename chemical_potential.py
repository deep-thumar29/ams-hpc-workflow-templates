#!/usr/bin/env python3
"""Convert between gas pressure and chemical potential for GCMC input.

    mu = mu0 + R T ln(P / P0)

mu0 is the chemical potential of the guest at temperature T and the reference
pressure P0 (default 1 bar), for example from a frequency calculation on the
isolated molecule. Use the same energy reference as your GCMC engine.

Examples
    python chemical_potential.py --mu0 -40.0 --T 298.15 --P 1e-4 1e-3 1e-2
    python chemical_potential.py --mu0 -40.0 --T 298.15 --mu -57.1
"""
import argparse
import math

R = 8.314462618e-3            # gas constant, kJ mol^-1 K^-1
HARTREE_TO_KJ = 2625.499639   # kJ mol^-1 per hartree


def mu_from_pressure(mu0, T, P, P0=1.0):
    """Chemical potential (kJ/mol) at pressure P (same unit as P0)."""
    return mu0 + R * T * math.log(P / P0)


def pressure_from_mu(mu0, T, mu, P0=1.0):
    """Pressure (same unit as P0) that corresponds to chemical potential mu."""
    return P0 * math.exp((mu - mu0) / (R * T))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--mu0", type=float, required=True, help="reference chemical potential, kJ/mol")
    ap.add_argument("--T", type=float, default=298.15, help="temperature in K (default 298.15)")
    ap.add_argument("--P0", type=float, default=1.0, help="reference pressure in bar (default 1)")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--P", type=float, nargs="+", help="pressure(s) in bar")
    group.add_argument("--mu", type=float, nargs="+", help="chemical potential(s) in kJ/mol")
    args = ap.parse_args()

    if args.P:
        print("P / bar\tmu / kJ mol-1\tmu / hartree")
        for P in args.P:
            mu = mu_from_pressure(args.mu0, args.T, P, args.P0)
            print(f"{P:.3e}\t{mu:.3f}\t{mu / HARTREE_TO_KJ:.6f}")
    else:
        print("mu / kJ mol-1\tP / bar")
        for mu in args.mu:
            print(f"{mu:.3f}\t{pressure_from_mu(args.mu0, args.T, mu, args.P0):.3e}")


if __name__ == "__main__":
    main()
