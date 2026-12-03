#!/usr/bin/env python3
"""Package a Project 2 leaderboard submission.

    make submit TEAM=<team>

Reads your numbers from your own reports, records them in claims.json, and
bundles the routed design so the course staff can run the official sign-off
on it. The leaderboard takes area, power and LVS from these reports:

    out/reports/sta_metrics.txt   timing (make sta)
    out/reports/summary.rpt       core area, "Total area of Core" (make pnr)
    out/reports/signoff_power.rpt power, "Total Power" in mW (make power)
    out/reports/lvs.rpt           LVS, "Run Result" (make lvs)

The power must be from your workload VCD: the Innovus log of the make power
run that wrote signoff_power.rpt must show activity on at least 95% of the
nets ("Total Nets" in its activity annotation summary). make submit packs
that log as out/reports/power.log.

The tarball holds:

    rtl/ scripts/ constraints/          your sources and flow
    out/cmac_top.{pnr.v,def,spef}      the routed netlist, layout and your SPEF
    out/reports/sta_*                   your Tempus reports
    out/reports/{summary,signoff_power,lvs}.rpt, power.log, drc.sum
    claims.json                         your numbers

Then submit the resulting submit-<team>-<time>.tar.gz on the course dashboard,
https://ood.betty.parcc.upenn.edu/pun/usr/radway/p2-dashboard/, or with tools/p2-submit gpdk045 <tarball>
(gpdk018 for the 18 nm kit).
"""
import argparse
import datetime as dt
import json
import re
import sys
import tarfile
from pathlib import Path

DESIGN = "cmac_top"
OUT = Path("out")
REPORTS = OUT / "reports"
REQUIRED = [OUT / f"{DESIGN}.pnr.v", OUT / f"{DESIGN}.def", OUT / f"{DESIGN}.spef",
            REPORTS / "sta_metrics.txt"]
# report -> (the make target that writes it, the pattern of the value it gives)
READ_FROM = {
    "summary.rpt": ("make pnr", r"^Total area of Core:\s*([0-9.]+)\s*um\^2"),
    "signoff_power.rpt": ("make power", r"^Total Power:\s*([0-9.eE+-]+)"),
    "lvs.rpt": ("make lvs", r"Run Result\s*:\s*(\S+)"),
}
# the power report must come from the power workload: the Innovus log of the
# run that wrote it (the one holding the report's time stamp) must show VCD
# activity on at least MIN_ACTIVITY of the nets
MIN_ACTIVITY = 0.95
REPORT_TIME = r"Date & Time:\s*(\S+ \S+)"
NET_ACTIVITY = r"Total Nets\s*:\s*(\d+)/(\d+)"
SOURCES = ["rtl", "scripts", "constraints", "Makefile"]


def read_metrics(path):
    m = {}
    for line in Path(path).read_text().splitlines():
        if line.strip():
            k, v = line.split()
            m[k] = float(v) if "." in v or "e" in v.lower() else int(v)
    return m


def from_report(name):
    """The value READ_FROM[name] picks out of out/reports/<name> (its last match)."""
    step, pattern = READ_FROM[name]
    path = REPORTS / name
    if not path.exists():
        sys.exit(f"error: {path} is missing; run {step} first")
    text = path.read_text(errors="replace")
    hits = re.findall(pattern, text, re.M)
    if not hits:
        sys.exit(f"error: {path} has no line matching '{pattern}'; re-run {step}")
    if name == "signoff_power.rpt" and not re.search(r"Power Units\s*=\s*1mW", text):
        sys.exit(f"error: {path} is not in mW; write it with report_power's default units")
    return hits[-1]


def power_log():
    """The make power log that wrote signoff_power.rpt, and its net activity coverage."""
    report = (REPORTS / "signoff_power.rpt").read_text(errors="replace")
    stamp = re.search(REPORT_TIME, report)
    if not stamp:
        sys.exit(f"error: {REPORTS / 'signoff_power.rpt'} has no Date & Time line; re-run make power")
    logs = sorted((p for p in OUT.glob("power.log*") if not p.name.startswith("power.logv")),
                  key=lambda p: p.stat().st_mtime, reverse=True)
    log = next((p for p in logs if stamp.group(1) in p.read_text(errors="replace")), None)
    if log is None:
        sys.exit("error: no out/power.log* from the make power run that wrote "
                 "signoff_power.rpt; re-run make power")
    hits = re.findall(NET_ACTIVITY, log.read_text(errors="replace"))
    covered = int(hits[-1][0]) / int(hits[-1][1]) if hits else 0.0
    if covered < MIN_ACTIVITY:
        sys.exit(f"error: {log} shows VCD activity on {covered:.0%} of nets (at least "
                 f"{MIN_ACTIVITY:.0%} needed): read out/cmac_gls.vcd with the right scope "
                 "in scripts/power.tcl and re-run make power")
    return log, covered


def sdc_period(path="constraints/cmac_top.sdc"):
    for line in Path(path).read_text().splitlines():
        hit = re.match(r"\s*set\s+CLK_PERIOD\s+([0-9.]+)", line)
        if hit:
            return float(hit.group(1))
    sys.exit(f"error: no 'set CLK_PERIOD' line in {path}")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--team", required=True, help="team name as registered on Canvas")
    a = ap.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", a.team):
        sys.exit("error: TEAM may use letters, digits, - and _ only (max 32)")
    missing = [str(p) for p in REQUIRED if not p.exists()]
    if missing:
        sys.exit("error: run make pnr and make sta first; missing " + ", ".join(missing))

    metrics = read_metrics(OUT / "reports" / "sta_metrics.txt")
    period = sdc_period()
    if abs(metrics.get("clk_period", period) - period) > 1e-6:
        sys.exit(f"error: sta_metrics.txt was timed at {metrics['clk_period']} ns but the "
                 f"SDC now says {period} ns; re-run make sta")

    area = float(from_report("summary.rpt"))
    power = float(from_report("signoff_power.rpt"))
    log, covered = power_log()
    lvs = from_report("lvs.rpt")

    now = dt.datetime.now().astimezone()
    claims = {
        "team": a.team,
        "submitted": now.isoformat(timespec="seconds"),
        "clk_period": period,
        "area_um2": area,
        "power_mw": power,
        "lvs": lvs,
        "power_activity": round(covered, 4),
        "team_sta": metrics,
    }
    (OUT / "claims.json").write_text(json.dumps(claims, indent=2) + "\n")

    name = f"submit-{a.team}-{now:%Y%m%d-%H%M%S}.tar.gz"
    with tarfile.open(name, "w:gz") as tar:
        for s in SOURCES:
            tar.add(s)
        for p in REQUIRED[:3]:
            tar.add(p)
        for p in sorted((OUT / "reports").glob("sta_*")):
            tar.add(p)
        for report in READ_FROM:
            tar.add(REPORTS / report)
        tar.add(log, arcname=str(REPORTS / "power.log"))
        if (REPORTS / "drc.sum").exists():
            tar.add(REPORTS / "drc.sum")
        tar.add(OUT / "claims.json", arcname="claims.json")

    w, h = metrics["setup_wns"], metrics["hold_wns"]
    print(f"{name}: T_clk {period:.3f} ns, setup WNS {w:+.3f} ns, hold WNS {h:+.3f} ns, "
          f"core area {area:.0f} um^2, power {power:.3f} mW ({covered:.0%} of nets from the VCD), LVS {lvs}")
    print(f"to submit it: give {Path(name).resolve()} on https://ood.betty.parcc.upenn.edu/pun/usr/radway/p2-dashboard/")
    print(f"           or: tools/p2-submit gpdk045 {name}   (gpdk018 for the 18 nm kit)")
    if w < 0 or h < 0:
        print("note: your own STA shows violations; the entry will not rank until "
              "the official sign-off is clean")
    if lvs != "MATCH":
        print("note: your LVS does not match; the entry will not rank until it does")


if __name__ == "__main__":
    main()
