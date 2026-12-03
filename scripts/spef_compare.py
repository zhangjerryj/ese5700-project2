#!/usr/bin/env python3
"""ESE 5700 Project 2, 3.1: compare two SPEF files (Innovus vs. Quantus).

    python3 scripts/spef_compare.py out/cmac_top.innovus.spef out/cmac_top.spef [net ...]

Prints, for each file, the number of nets and the total net capacitance
(sum of the *D_NET totals, which include coupling caps), and for every net
named on the command line its total C and its total R (sum of its *RES
segments). Nets can be given as full hierarchical names, as in the timing
report (escapes such as '\\[' are ignored when matching).
"""
import re
import sys

UNIT = {"F": 1.0, "PF": 1e-12, "FF": 1e-15, "NF": 1e-9, "UF": 1e-6,
        "OHM": 1.0, "KOHM": 1e3, "MOHM": 1e6}


def unit(line):
    _, scale, name = line.split()[:3]
    return float(scale) * UNIT[name.upper()]


def norm(name):
    return name.replace("\\", "")


def parse(path):
    cu, ru = 1e-12, 1.0
    names, nets = {}, {}
    cur, section = None, None
    with open(path, errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line or line.startswith("//"):
                continue
            if line.startswith("*C_UNIT"):
                cu = unit(line)
            elif line.startswith("*R_UNIT"):
                ru = unit(line)
            elif line.startswith("*NAME_MAP"):
                section = "map"
            elif section == "map" and re.match(r"^\*\d+\s", line):
                key, val = line.split(None, 1)
                names[key] = norm(val)
            elif line.startswith("*D_NET"):
                _, ref, cap = line.split()[:3]
                net = names.get(ref, norm(ref))
                cur = nets.setdefault(net, [0.0, 0.0])
                cur[0] = float(cap) * cu
                section = "net"
            elif line.startswith("*RES"):
                section = "res"
            elif line.startswith(("*CAP", "*CONN")):
                section = "net"
            elif line.startswith("*END"):
                cur, section = None, None
            elif section == "res" and cur is not None:
                parts = line.split()
                if len(parts) >= 4:
                    cur[1] += float(parts[3]) * ru
    return nets


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    a_path, b_path, wanted = sys.argv[1], sys.argv[2], [norm(n) for n in sys.argv[3:]]
    a, b = parse(a_path), parse(b_path)
    print(f"{'':28s} {'nets':>8s} {'total C (pF)':>14s}")
    for label, nets in ((a_path, a), (b_path, b)):
        total = sum(c for c, _ in nets.values())
        print(f"{label[-28:]:28s} {len(nets):8d} {total * 1e12:14.3f}")
    ta = sum(c for c, _ in a.values())
    tb = sum(c for c, _ in b.values())
    if ta:
        print(f"total C difference (second vs first): {100 * (tb - ta) / ta:+.2f} %")
    for net in wanted:
        print(f"\nnet {net}")
        for label, nets in ((a_path, a), (b_path, b)):
            c, r = nets.get(net, (float("nan"), float("nan")))
            print(f"  {label[-28:]:28s} C = {c * 1e15:9.3f} fF   R = {r:9.3f} ohm")


if __name__ == "__main__":
    main()
