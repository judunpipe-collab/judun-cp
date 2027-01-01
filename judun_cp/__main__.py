# -*- coding: utf-8 -*-
"""Command-line engineering quick-calculator for judun_cp (`python -m judun_cp`)."""

import argparse
import json
import judun_cp as cp


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="judun-cp",
        description="judun-cp v2.0.0 — Analytical Cathodic Protection & AC Mitigation CLI (https://www.juduncp.com/en/python-docs)",
    )
    sub = parser.add_subparsers(dest="cmd")

    p_bed = sub.add_parser("groundbed", help="Sunde parallel vertical groundbed resistance & TRU station sizer")
    p_bed.add_argument("--rho", type=float, default=25.0, help="Soil resistivity (Ohm.m)")
    p_bed.add_argument("--anodes", type=int, default=8, help="Number of vertical canisters/anodes")
    p_bed.add_argument("--length", type=float, default=2.0, help="Active canister/column length (m)")
    p_bed.add_argument("--diameter", type=float, default=0.219, help="Canister/column diameter (m)")
    p_bed.add_argument("--spacing", type=float, default=5.0, help="Center-to-center spacing (m)")
    p_bed.add_argument("--amps", type=float, default=25.0, help="Total required protection current (A DC)")

    p_ac = sub.add_parser("ac-risk", help="ISO 18086 / NACE SP0177 induced AC corrosion current density check")
    p_ac.add_argument("--vac", type=float, required=True, help="Measured steady-state induced AC pipe voltage (V rms)")
    p_ac.add_argument("--rho", type=float, default=25.0, help="Soil resistivity (Ohm.m)")

    p_ref = sub.add_parser("ref-convert", help="Convert pipe-to-electrolyte potential between CSE, AGCL, ZN, SCE, SHE")
    p_ref.add_argument("--mv", type=float, required=True, help="Measured potential in mV (e.g. -800)")
    p_ref.add_argument("--from-ref", default="AGCL", help="Source reference cell (CSE, AGCL, AGCL_35M, SCE, ZN, SHE)")
    p_ref.add_argument("--to-ref", default="CSE", help="Target reference cell")

    args = parser.parse_args()
    if args.cmd == "groundbed":
        bed = cp.sunde_parallel_groundbed(args.rho, args.anodes, args.length, args.diameter, args.spacing)
        tru = cp.size_iccp_rectifier_station(args.amps, bed["r_groundbed_ohm"])
        print(json.dumps({"groundbed": bed, "rectifier_sizing": tru}, indent=2))
    elif args.cmd == "ac-risk":
        print(json.dumps(cp.induced_ac_current_density(args.vac, args.rho), indent=2))
    elif args.cmd == "ref-convert":
        out = cp.convert_reference_potential(args.mv, args.from_ref, args.to_ref)
        print(json.dumps({"input_mv": args.mv, "from": args.from_ref.upper(), "to": args.to_ref.upper(), "converted_mv": out}, indent=2))
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
