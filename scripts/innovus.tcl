# ESE 5700 Project 2 -- place and route of cmac_top in Cadence Innovus.
#   make pnr                       all stages
#   make pnr STAGES="floorplan"    one stage at a time (each saves a database
#                                  in out/db/ and the next one restores it)
# Complete the TODO sections. Keep the database names and the outputs of
# the finish stage: make sta, make gls, make power and make submit read them.
source scripts/setup.tcl
file mkdir $OUT/reports $OUT/db

set STAGES [expr {[info exists env(STAGES)] && $env(STAGES) ne "" ?
                  $env(STAGES) : "floorplan place cts route finish"}]

proc save_db {stage} {
  global OUT
  # saveDesign cannot replace an existing database on PARCC's file system
  # (Tcl's recursive delete fails there), so remove the old one first
  exec rm -rf $OUT/db/$stage.enc $OUT/db/$stage.enc.dat $OUT/db/$stage.enc.dat.tmp
  saveDesign $OUT/db/$stage.enc
}

proc restore_after {stage} {
  global OUT DESIGN
  restoreDesign $OUT/db/$stage.enc.dat $DESIGN
}

# ---- floorplan knobs (environment variables). Defaults = the design chosen
# in Part 2.6 and signed off in Part 3 (80% utilization, 1.8 um output pitch).
#   UTIL=0.80      target core utilization (std-cell area / core area)
#   AR=1.0         core aspect ratio, height / width
#   PINPLAN=flow   flow: dat_* West, wt_* North, out_*/done East, clk/rstn South
#                  west: all inputs West, all outputs East
#   OUTPITCH=1.8   East-edge output pin pitch (um). At 80% the 2.0 um pitch put
#                  out_pvld/done in the die corners; the Part 2 70% baseline
#                  used UTIL=0.70 OUTPITCH=2.0.
proc envor {name def} {
  if {[info exists ::env($name)] && $::env($name) ne ""} { return $::env($name) }
  return $def
}
set UTIL     [envor UTIL 0.80]
set AR       [envor AR 1.0]
set PINPLAN  [envor PINPLAN flow]
set OUTPITCH [envor OUTPITCH 1.8]
puts "PNR KNOBS: UTIL=$UTIL AR=$AR PINPLAN=$PINPLAN OUTPITCH=$OUTPITCH"

# ======================================================== 1. floorplan
if {[lsearch $STAGES floorplan] >= 0} {
  set init_verilog   $OUT/$DESIGN.syn.v
  set init_top_cell  $DESIGN
  set init_lef_file  $LEF_FILES
  set init_mmmc_file scripts/mmmc.tcl
  set init_pwr_net   $PWR_NET
  set init_gnd_net   $GND_NET
  init_design

  # ---- 2.1: core size and shape.
  # Genus cell area 22,979 um^2 / UTIL 0.70 -> ~32,800 um^2 core, ~181 x 181 um
  # for AR 1.0 (rows are 1.71 um, sites 0.2 um). 10 um core-to-die margin on
  # every side holds the power ring (offset 1 + 2 x (width 2 + spacing 2) = 9 um).
  floorPlan -site $SITE -r $AR $UTIL 10 10 10 10

  # ---- 2.1: pin placement.
  # 159 inputs + clk/rstn, 91 outputs. The datapath flows from the operand
  # registers (rt_in / active) through the 4 MAC cells to the output stage, so:
  #   flow : dat_* (82) on the West edge, wt_* (77) on the North edge,
  #          out_* + done (91) on the East edge, clk + rstn on the South edge.
  #   west : every input on the West edge, every output on the East edge.
  # Horizontal edges use Metal4 (vertical layer), vertical edges Metal3
  # (horizontal layer); Metal1/2 are left to cell pins, Metal8/9 to power.
  set p_dat [dbGet top.terms.name dat_*]
  set p_wt  [dbGet top.terms.name wt_*]
  set p_out [concat [dbGet top.terms.name out_*] done]
  set p_ctl [list clk rstn]
  # Pins are centred on each edge at a fixed pitch (2 um = 10 routing tracks),
  # which keeps them out of the die corners (spreadType side put the end pins
  # in the corner masks). 91 pins x 2 um = 182 um < 200 um edge.
  # PINPLAN=west puts 161 pins on one edge, so it uses a 1.2 um pitch there.
  if {$PINPLAN eq "west"} {
    set plan [list Left Metal3 1.2 [concat $p_dat $p_wt $p_ctl] Right Metal3 $OUTPITCH $p_out]
  } else {
    set plan [list Left Metal3 2.0 $p_dat Top Metal4 2.0 $p_wt \
                   Right Metal3 $OUTPITCH $p_out Bottom Metal4 20.0 $p_ctl]
  }
  setPinAssignMode -pinEditInBatch true
  foreach {side layer pitch pins} $plan {
    editPin -pin $pins -side $side -layer $layer -spreadType center \
            -spacing $pitch -unit MICRON -spreadDirection clockwise -fixOverlap 1
  }
  setPinAssignMode -pinEditInBatch false

  # ---- 2.2: power and ground connections and the power grid.
  # Hand sizing (part2/notes/2_2_power_grid.md): at 2x the Genus power the
  # worst static drop is a few mV, far under 5% of 0.9 V = 45 mV, so the grid
  # is sized for robustness, not IR: ring on the two thick top layers,
  # vertical Metal10 stripes every 40 um, Metal1 follow-pin rails in every row.
  globalNetConnect $PWR_NET -type pgpin -pin $PWR_PIN -inst * -override
  globalNetConnect $GND_NET -type pgpin -pin $GND_PIN -inst * -override
  globalNetConnect $PWR_NET -type tiehi -inst *
  globalNetConnect $GND_NET -type tielo -inst *

  # Part 3 change: the grid uses Metal8/Metal9, not Metal10/Metal11. The GPDK
  # stream-out map (soce/streamOut.map) stops at Metal9/Via8, so Metal10/11 and
  # Via9/10 never reached the GDS: the ring and stripes vanished and LVS saw
  # every row's rails as separate nets (99 extra nets, MISMATCH). Metal8/9
  # have the same sheet resistance (0.0214 ohm/sq), so the 2.2 IR estimate
  # is unchanged. Signal routing stays at or below Metal9 for the same reason.
  addRing -nets [list $PWR_NET $GND_NET] -type core_rings -follow core \
          -layer {top Metal9 bottom Metal9 left Metal8 right Metal8} \
          -width 2 -spacing 2 -offset 1
  addStripe -nets [list $PWR_NET $GND_NET] -layer Metal8 -direction vertical \
            -width 2 -spacing 2 -set_to_set_distance 40 \
            -start_from left -start_offset 20
  sroute -connect {corePin} -nets [list $PWR_NET $GND_NET] \
         -corePinTarget {ring stripe} -allowLayerChange 1 \
         -layerChangeRange {Metal1(1) Metal9(9)} \
         -crossoverViaLayerRange {Metal1(1) Metal9(9)} \
         -targetViaLayerRange {Metal1(1) Metal9(9)}

  # ---- floorplan reports
  set fh [open $OUT/reports/floorplan.rpt w]
  puts $fh "knobs: UTIL=$UTIL AR=$AR PINPLAN=$PINPLAN"
  puts $fh "die box  (um): [dbGet top.fPlan.box]"
  puts $fh "core box (um): [dbGet top.fPlan.coreBox]"
  puts $fh "rows: [llength [dbGet top.fPlan.rows]]"
  puts $fh "std cells: [llength [dbGet top.insts]]  cell area (um^2): [expr [join [dbGet top.insts.area] +]]"
  close $fh
  catch {checkFPlan -reportUtil > $OUT/reports/floorplan_check.rpt}
  catch {checkPinAssignment -outFile $OUT/reports/floorplan_pins.rpt}
  catch {verify_PG_short -no_routing_blkg > $OUT/reports/floorplan_pg_short.rpt}

  save_db floorplan
}

# ======================================================== 2. placement
if {[lsearch $STAGES place] >= 0} {
  if {[lsearch $STAGES floorplan] < 0} { restore_after floorplan }

  # ---- 2.3: placement and pre-CTS optimization (ideal clocks); reports.
  setDesignMode -process 45
  # nothing above Metal9 reaches the GDS (see the power grid note above)
  setDesignMode -topRoutingLayer Metal9
  setTieHiLoMode -cell {TIEHI TIELO} -maxFanout 8
  place_opt_design -out_dir $OUT/reports/place_opt
  # tie cells (84 TIELO + 1 TIEHI here) are added after placement, so
  # legalize them; without refinePlace checkPlace reports ~670 overlaps
  catch {addTieHiLo}
  refinePlace

  set R $OUT/reports
  timeDesign -preCTS -outDir $R/place_timedesign -prefix place
  report_timing -max_paths 1  > $R/place_timing.rpt
  report_timing -max_paths 20 > $R/place_timing_top20.rpt
  catch {checkPlace $R/place_check.rpt}
  catch {checkFPlan -reportUtil > $R/place_util.rpt}
  catch {report_area > $R/place_area.rpt}
  catch {reportDensityMap > $R/place_density.rpt}
  catch {reportCongestion -hotSpot -overflow > $R/place_congestion.rpt}
  catch {report_congestion -hotspot > $R/place_congestion_hotspot.rpt}

  save_db place
}

# ======================================================== 3. clock tree
if {[lsearch $STAGES cts] >= 0} {
  if {[lsearch $STAGES place] < 0} { restore_after place }

  # ---- TODO(2.4): clock-tree synthesis and post-CTS optimization; reports.
       
set R $OUT/reports/cts
  file mkdir $R

  # Build the clock-tree specification from the timing constraints.
  create_ccopt_clock_tree_spec

  set_ccopt_property buffer_cells {
    CLKBUFX2 CLKBUFX3 CLKBUFX4 CLKBUFX6
    CLKBUFX8 CLKBUFX12 CLKBUFX16 CLKBUFX20
  }
  set_ccopt_property inverter_cells {
    CLKINVX1 CLKINVX2 CLKINVX3 CLKINVX4 CLKINVX6
    CLKINVX8 CLKINVX12 CLKINVX16 CLKINVX20
  }

  set_ccopt_property target_skew 50ps
  set_ccopt_property target_max_trans 100ps
  set_ccopt_property max_fanout 32
  set_ccopt_property update_io_latency false

  # PODv2 database from place_opt_design.
  clock_opt_design -cts

  # Record timing before post-CTS optimization.
  timeDesign -postCTS -outDir $R/before_opt -prefix setup
  timeDesign -postCTS -hold -outDir $R/before_opt -prefix hold

  # Repair setup/electrical violations, then hold violations.
  setOptMode -fixFanoutLoad true
  optDesign -postCTS -outDir $R/setup_opt
  optDesign -postCTS -hold -outDir $R/hold_opt

  # Final CTS reports.
  timeDesign -postCTS -outDir $R -prefix setup
  timeDesign -postCTS -hold -outDir $R -prefix hold
  report_ccopt_clock_trees -file $R/clock_trees.rpt
  report_ccopt_skew_groups -file $R/skew_groups.rpt
  checkPlace $R/place_check.rpt

  saveNetlist $OUT/$DESIGN.cts.v

  save_db cts
}

# ======================================================== 4. routing
if {[lsearch $STAGES route] >= 0} {
  if {[lsearch $STAGES cts] < 0} { restore_after cts }

  # ---- TODO(2.5): routing and post-route optimization; reports.

set R $OUT/reports/route
  file mkdir $R

  # Global and detailed signal routing.
  setNanoRouteMode -routeWithTimingDriven true
  routeDesign -globalDetail

  # Required analysis settings for post-route timing/optimization.
  setAnalysisMode -analysisType onChipVariation -cppr both

  timeDesign -postRoute -outDir $R/before_opt -prefix setup
  timeDesign -postRoute -hold -outDir $R/before_opt -prefix hold

  # Combined setup and hold optimization.
  setOptMode -fixFanoutLoad true
  optDesign -postRoute -setup -hold -outDir $R/optimization

  # Final timing and physical checks.
  timeDesign -postRoute -outDir $R -prefix setup
  timeDesign -postRoute -hold -outDir $R -prefix hold

  checkPlace $R/place_check.rpt
  verify_drc -report $R/drc.rpt
  verifyConnectivity -type all -report $R/connectivity.rpt
  verifyProcessAntenna -reportfile $R/antenna.rpt

  reportRoute > $R/wirelength.rpt
  report_ccopt_clock_trees -file $R/clock_trees.rpt
  report_ccopt_skew_groups -file $R/skew_groups.rpt

  # Export for simulation of this routed variant.
  saveNetlist $OUT/$DESIGN.route.v


  save_db route
}

# ======================================================== 5. finish + export
if {[lsearch $STAGES finish] >= 0} {
  if {[lsearch $STAGES route] < 0} { restore_after route }

  # ---- TODO(2.5): finish the layout and run the physical checks.
  set R $OUT/reports/finish
  file mkdir $R

  # Establish supply connections before inserting physical fillers.
  globalNetConnect $PWR_NET -type pgpin -pin $PWR_PIN -all
  globalNetConnect $GND_NET -type pgpin -pin $GND_PIN -all

  # Fill unused standard-cell sites.
  addFiller -cell $FILLER_CELLS -prefix FILLER
  applyGlobalNets

  # Check the finished layout.
  checkFiller
  checkPlace $R/place_check.rpt
  checkPinAssignment -outFile $R/pins.rpt
  verify_drc -report $R/drc.rpt
  verifyConnectivity -type all -report $R/connectivity.rpt
  verifyProcessAntenna -reportfile $R/antenna.rpt

  # Record timing after finishing.
  setAnalysisMode -analysisType onChipVariation -cppr both
  timeDesign -postRoute -outDir $R -prefix setup
  timeDesign -postRoute -hold -outDir $R -prefix hold

  # ---- 3.1: parasitic extraction for sign-off, written as SPEF.
  # First Innovus's own post-route extractor (what optDesign has been timing
  # with), kept for the 3.1 comparison; then Quantus (effort signoff) through
  # the QRC tech file, which is the SPEF that make sta and make submit use.
  # The QRC deck names its layers differently from the LEF; QRC_LAYERMAP
  # (scripts/setup.tcl) is the map between them.
  setExtractRCMode -engine postRoute -effortLevel medium -coupled true
  extractRC
  rcOut -spef $OUT/$DESIGN.innovus.spef -rc_corner rc_typ
  timeDesign -postRoute -outDir $R/extract_innovus -prefix setup

  setExtractRCMode -engine postRoute -effortLevel signoff -coupled true \
                   -lefTechFileMap $QRC_LAYERMAP
  extractRC
  rcOut -spef $OUT/$DESIGN.spef -rc_corner rc_typ
  timeDesign -postRoute -outDir $R/extract_quantus -prefix setup

  summaryReport -noHtml -outfile $OUT/reports/summary.rpt   ;# core area for make submit
  saveNetlist $OUT/$DESIGN.pnr.v
  saveNetlist $OUT/$DESIGN.pnr.lvs.v -includePowerGround -excludeLeafCell
  defOut -floorplan -netlist -routing $OUT/$DESIGN.def
  streamOut $OUT/$DESIGN.gds -mapFile $GDS_MAP -merge $CELL_GDS -units 2000 -mode ALL
  save_db final
}
exit
