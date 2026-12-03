#!/bin/bash
# ESE 5700 Project 2 -- CLK_PERIOD sweep for 1.2c (and later 1.4 variants).
#
# Usage (from the repo top, tools loaded):
#   bash scripts/sweep_period.sh <tag> <period_ns> [<period_ns> ...]
#   e.g. bash scripts/sweep_period.sh baseline 6.0 5.2 4.6 4.2 3.8 3.4
# Extra make variables pass through the environment, e.g.
#   RETIME=1 bash scripts/sweep_period.sh retime 5.2 4.0 3.0
#
# For each period it edits CLK_PERIOD in constraints/cmac_top.sdc, re-runs
# the power workload at that period (make vcd, so the VCD's toggle RATES match
# the clock; set NOVCD=1 to skip), runs make syn, copies out/reports to out/sweep/<tag>/P<period>/, and appends
# one line to out/sweep/<tag>/summary.csv. The SDC is restored at the end.
set -euo pipefail
TAG=$1; shift
SDC=constraints/cmac_top.sdc
ORIG=$(awk '/^set CLK_PERIOD/ {print $3}' $SDC)
cp $SDC $SDC.sweep_backup

restore_on_exit() {
  if [ -f "$SDC.sweep_backup" ]; then
    cp "$SDC.sweep_backup" "$SDC"
    echo "SDC restored. Regenerate the VCD before the next synthesis."
  fi
}
trap restore_on_exit EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

DIR=out/sweep/$TAG
mkdir -p $DIR logs
CSV=$DIR/summary.csv
[ -f $CSV ] || echo "tag,period_ns,slack_ps,tns_ps,viol_paths,cell_area_um2,flops,power_mW" > $CSV

for P in "$@"; do
    echo "=== $TAG: CLK_PERIOD = $P ns"
  sed -i "s/^set CLK_PERIOD [0-9.]*/set CLK_PERIOD $P/" $SDC
  if [ -z "${NOVCD:-}" ]; then
    make vcd SIM=xrun > logs/vcd_${TAG}_P${P}.log 2>&1
    grep -q "tb_cmac: PASS" "logs/vcd_${TAG}_P${P}.log" || {
	echo "ERROR: power workload did not PASS at $P"
	exit 1
    }
  fi
  make syn > logs/syn_${TAG}_P${P}.log 2>&1
  R=$DIR/P$P
  rm -rf $R; cp -r out/reports $R
  read SLACK TNS VIOL < <(awk '$1=="clk" && NF==4 {print $2, $3, $4; exit}' $R/syn_qor.rpt)
  AREA=$(awk '/^Cell Area/ {print $3; exit}' $R/syn_qor.rpt)
  FF=$(awk '/^Sequential Instance Count/ {print $4; exit}' $R/syn_qor.rpt)
  PW=$(awk '/Subtotal/ {printf "%.4f", $5*1000; exit}' $R/syn_power.rpt)
  echo "$TAG,$P,$SLACK,$TNS,$VIOL,$AREA,$FF,$PW" | tee -a $CSV
done

cp $SDC.sweep_backup $SDC && rm $SDC.sweep_backup
if [ -z "${NOVCD:-}" ]; then
  echo "Restoring out/cmac_rtl.vcd at CLK_PERIOD $ORIG"
  make vcd SIM=xrun > logs/vcd_restore.log 2>&1
fi
echo "SDC restored to CLK_PERIOD $ORIG. Results: $CSV"
cat $CSV
