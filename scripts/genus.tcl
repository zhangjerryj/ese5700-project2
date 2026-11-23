# ESE 5700 Project 2 -- logic synthesis of cmac_top in Cadence Genus.
#   make syn
# Complete the TODO sections. The rest of the kit reads the outputs at the
# bottom, so keep their names: out/cmac_top.syn.v (make gls0, make pnr),
# out/cmac_top.syn.sdc and out/lec.do (make lec).
source scripts/setup.tcl
file mkdir $OUT/reports

# ---- optional knobs for 1.4 variants (environment variables, default off):
#   RETIME=1   Genus retiming of the MAC cells        (1.4a)
#   CG=1       Genus clock-gating insertion with ICGs (1.4d)
#   FLAT=1     let Genus ungroup the hierarchy (default keeps it, so the
#              area/power/FF reports can be split by submodule)
proc knob {name} {
  expr {[info exists ::env($name)] && $::env($name) ne "" && $::env($name) ne "0"}
}

# ---- libraries
set_db init_lib_search_path $LIB_DIR
set_db library $LIB_FILES
set_db lef_library $LEF_FILES

# ---- read and elaborate the RTL named in rtl/filelist.f
set rtl_files {}
foreach line [split [read [open $RTL_FILELIST]] "\n"] {
  set line [string trim $line]
  if {$line ne "" && ![string match "//*" $line]} { lappend rtl_files $line }
}
set_db hdl_language sv
read_hdl -define SYNTHESIS $rtl_files
elaborate $DESIGN
read_sdc $SDC_FILE

# ---- TODO(1.2): synthesize the design to the library.
# Keep the hierarchy so every report can be split by submodule
# (rt_in, active, mac_0..3, rt_out, top).
if {![knob FLAT]} {
  set_db auto_ungroup none
}
set_db syn_generic_effort medium
set_db syn_map_effort     high
set_db syn_opt_effort     high

# ---- TODO(1.4): your synthesis-side optimizations. Record every setting
# you change in the ablation table.
if {[knob CG]} {
  # 1.4d: Genus inserts library ICGs on registers with a load enable
  set_db lp_insert_clock_gating true
  puts "KNOB: clock gating ON"
}
if {[knob RETIME]} {
  # 1.4a: retime the MAC cells (registers move across the multiply-add)
  set_db [get_db modules *CMAC_CORE_mac*] .retime true
  puts "KNOB: retiming of MAC cells ON"
}

# Read the RTL power workload before synthesis so Genus carries the
# switching activity through mapping (make vcd writes it).
set VCD $OUT/cmac_rtl.vcd
set have_vcd [file exists $VCD]
if {$have_vcd} {
  if {[catch {read_stimulus -file $VCD -dut_instance /tb_cmac/dut -format vcd} err]} {
    puts "read_stimulus failed ($err); trying read_vcd"
    read_vcd -static -vcd_scope tb_cmac/dut $VCD
  }
  puts "POWER: activity annotated from $VCD"
} else {
  puts "POWER: $VCD not found -- power uses default activity (run make vcd first)"
}

syn_generic
syn_map
syn_opt

# ---- TODO(1.2): reports for 1.2 to 1.4, written to $OUT/reports/syn_*.rpt.
# Power with activity needs the RTL power workload (make vcd writes
# $OUT/cmac_rtl.vcd; the design instance in the testbench is tb_cmac/dut).
set R $OUT/reports
report_qor                   > $R/syn_qor.rpt
report_area                  > $R/syn_area.rpt
report_gates                 > $R/syn_gates.rpt
report_timing                > $R/syn_timing.rpt
report_timing -max_paths 20  > $R/syn_timing_top20.rpt
catch {report_dp             > $R/syn_dp.rpt}
catch {check_design -all     > $R/syn_check.rpt}
catch {report_clock_gating   > $R/syn_clock_gating.rpt}

# Power: by category (clock/register/logic, leakage/internal/switching)
# and by hierarchy.
if {$have_vcd} { catch {compute_power -mode average} }
set fh [open $R/syn_power.rpt w]
puts $fh "# activity: [expr {$have_vcd ? $VCD : {DEFAULT (no VCD)}}]"
close $fh
report_power >> $R/syn_power.rpt
catch {report_power -by_hierarchy -levels 3 > $R/syn_power_hier.rpt}

# Flip-flop count by submodule (to check the hand count in 1.1b).
set total -1
if {[catch {
set groups {u_rt_in u_active u_mac_0 u_mac_1 u_mac_2 u_mac_3 u_rt_out u_cfg}
foreach g $groups { set cnt($g) 0 }
set cnt(core_other) 0
set cnt(top) 0
set total 0
foreach i [get_db insts -if {.is_sequential==true}] {
  incr total
  set hit 0
  foreach g $groups {
    if {[string match "*/u_core/$g/*" $i]} { incr cnt($g); set hit 1; break }
  }
  if {!$hit} {
    if {[string match "*/u_core/*" $i]} { incr cnt(core_other) } else { incr cnt(top) }
  }
}
set fh [open $R/syn_flops.rpt w]
puts $fh "Sequential cells by submodule (cmac_top)"
foreach g [concat $groups core_other top] { puts $fh [format "%-12s %6d" $g $cnt($g)] }
puts $fh [format "%-12s %6d" TOTAL $total]
close $fh
} err]} { puts "FLOP COUNT FAILED: $err" }

puts "SUMMARY: flops=$total  vcd=$have_vcd"

# ---- outputs
report_timing -from [get_ports {dat_* wt_*}] -max_paths 10 > $R/syn_io_inputs.rpt
report_timing -to [all_outputs] -max_paths 10 > $R/syn_io_outputs.rpt
write_hdl > $OUT/$DESIGN.syn.v
write_sdc > $OUT/$DESIGN.syn.sdc
write_do_lec -golden_design rtl -revised_design $OUT/$DESIGN.syn.v \
             -logfile $OUT/reports/lec.log > $OUT/lec.do
puts "PART1_SYNTHESIS_COMPLETE"
exit