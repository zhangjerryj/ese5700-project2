# ESE 5700 Project 2 -- power of the routed design in Innovus.
#   make power   (after make pnr and make gls_power)
# The activity is out/cmac_gls.vcd: the power workload simulated on the
# routed netlist with SDF; the design instance is tb_cmac/dut.
source scripts/setup.tcl
file mkdir $OUT/reports
restoreDesign $OUT/db/final.enc.dat $DESIGN

# ---- 3.7: vector-based power analysis of the workload. Totals go to
# $OUT/reports/signoff_power.rpt (make submit reads "Total Power" from it, in
# mW) and the breakdowns 3.7 asks for to $OUT/reports/signoff_power_*.rpt.
set R $OUT/reports
set_power_analysis_mode -method static -analysis_view view_tt
read_activity_file -reset
read_activity_file -format VCD -scope tb_cmac/dut $OUT/cmac_gls.vcd
# prints the annotation summary ("Total Nets : n/N") that make submit checks
propagate_activity
catch {get_activity -report_cell_group_activity_summary}
catch {dump_unannotated_nets -type vcd -file $R/signoff_power_unannotated.rpt}

# totals and the clock / register / combinational / leakage split
report_power -outfile $R/signoff_power.rpt
# by submodule (u_active, u_mac_0..3, u_rt_out, top)
catch {report_power -hierarchy 3 -outfile $R/signoff_power_hier.rpt}
# clock network on its own
catch {report_power -clock_network all -outfile $R/signoff_power_clock.rpt}

# make submit finds this run's log by the report's time stamp, which Innovus
# does not echo to the log (its progress lines can be a second off), so echo
# it. Innovus's Puts writes to the log file; plain Tcl puts does not.
set fh [open $R/signoff_power.rpt]
foreach line [split [read $fh] "\n"] {
  if {[string match "*Date & Time:*" $line] || [string match "Total*Power:*" $line]} {
    Puts "signoff_power.rpt: $line"
  }
}
close $fh
exit
