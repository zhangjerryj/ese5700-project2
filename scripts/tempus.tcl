# ESE 5700 Project 2 -- sign-off static timing analysis in Cadence Tempus.
#   make sta
# Times the routed design (out/cmac_top.pnr.v, out/cmac_top.spef) at the
# single corner in scripts/setup.tcl, for both setup and hold. This run is
# your estimate of the official sign-off (handout 3.3).
# Keep the two outputs at the bottom: make gls reads the SDF, and make submit
# reads the metrics file.
source scripts/setup.tcl
file mkdir $OUT/reports
set R $OUT/reports

# ---- 3.2: load the libraries, the routed netlist, the constraints and the
# parasitics, and set up the analysis.
# One corner (gsclib045 slow, 0.9 V / 125 C) for both setup and hold, the
# provided SDC with our CLK_PERIOD, and the Quantus SPEF from make pnr.
read_lib $LIB_FILES
read_verilog $OUT/$DESIGN.pnr.v
set_top_module $DESIGN
read_sdc $SDC_FILE
read_spef $OUT/$DESIGN.spef

# Clock tree exists now, so clocks are propagated (the SDC leaves this to the
# scripts). OCV with CPPR matches the Innovus post-route settings; with no
# derates set, OCV changes nothing except removing common-path pessimism.
# These are the knobs to revisit in 3.3 when correlating with the official run.
set_propagated_clock [all_clocks]
set_analysis_mode -analysisType onChipVariation -cppr both

# 3.3c correlation knobs (environment variables), so variants can be compared
# without editing this file; the defaults are the settings we sign off with.
#   STA_SI=1      SI-aware delay calculation (the official run is "SI-aware")
#   STA_PROC=45   design process node for Tempus's defaults (it assumes 65 nm
#                 otherwise; our Innovus flow uses setDesignMode -process 45)
# Measured against the first official run (setup +0.828, hold +0.171):
#   SI off, 65 nm: setup +0.841 (13 ps optimistic), hold +0.171
#   SI on,  65 nm: setup +0.741 (87 ps pessimistic), hold +0.170
proc envor {name def} {
  if {[info exists ::env($name)] && $::env($name) ne ""} { return $::env($name) }
  return $def
}
#   STA_ENGINE=aae|default   force the AAE delay-calculation engine or leave
#                 Tempus's default (first SI runs forced aae together with SI)
#   SI on/off and process 45/65 measured: process changes nothing (+-1 ps).
set STA_SI     [envor STA_SI 1]
set STA_PROC   [envor STA_PROC 45]
set STA_ENGINE [envor STA_ENGINE aae]
puts "STA KNOBS: STA_SI=$STA_SI STA_PROC=$STA_PROC STA_ENGINE=$STA_ENGINE"
if {$STA_PROC ne "none"} { set_design_mode -process $STA_PROC }
if {$STA_ENGINE eq "aae"} {
  set_delay_cal_mode -engine aae -SIAware [expr {$STA_SI ? "true" : "false"}]
} else {
  set_delay_cal_mode -SIAware [expr {$STA_SI ? "true" : "false"}]
}
update_timing -full

# ---- 3.2: reports, written to $R/sta_*.rpt.
# 3.2a: summary, setup/hold WNS/TNS, design-rule violations, check_timing
catch {report_analysis_summary          > $R/sta_summary.rpt}
check_timing -verbose                   > $R/sta_check_timing.rpt
report_constraint -all_violators        > $R/sta_violators.rpt
report_constraint -drv_violation_type max_transition  -all_violators > $R/sta_drv_tran.rpt
report_constraint -drv_violation_type max_capacitance -all_violators > $R/sta_drv_cap.rpt
report_constraint -drv_violation_type max_fanout      -all_violators > $R/sta_drv_fanout.rpt

# 3.2b: worst setup and hold paths element by element, with the clock paths
# and the nets shown separately so cell delay and wire delay can be split.
set fmt {timing_point cell arc edge fanout load slew incr_delay delay arrival}
foreach {name el} {setup late hold early} {
  if {[catch {report_timing -$el -max_paths 1 -path_type full_clock -net \
                -format $fmt > $R/sta_${name}_worst.rpt}]} {
    report_timing -$el -max_paths 1 -path_type full_clock -net > $R/sta_${name}_worst.rpt
  }
  report_timing -$el -max_paths 20 -nworst 1 > $R/sta_${name}_top20.rpt
}
# 3.2c: the shortest hold paths are the first to fail at a fast corner
report_timing -early -max_paths 50 -nworst 1 -path_type summary > $R/sta_hold_top50_summary.rpt
catch {report_clock_timing -type skew  > $R/sta_clock_skew.rpt}
catch {report_clock_timing -type latency > $R/sta_clock_latency.rpt}

# ---- outputs
source scripts/sta_metrics.tcl
p2_write_metrics $R/sta_metrics.txt
write_sdf -version 3.0 -edges noedge -recompute_delay_calc $OUT/$DESIGN.sdf
exit
