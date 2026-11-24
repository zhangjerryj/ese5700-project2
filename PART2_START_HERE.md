# Part 2 starting point

Use this original project2 directory for Part 2. The final Part 1 design, constraints, generated netlist, power VCD and evidence have been synchronized here from project2-addendum.

Final architecture: shared signed dot-product bit heap, carry-save pipeline, operand isolation, clock gating, and trimmed input/output transport stages. External latency is five cycles and throughput remains one beat per cycle.

CLK_PERIOD = 6 ns; synthesis WNS = 232.8 ps; area = 22978.638 um2; power = 1.47646 mW; FOM_syn = 54525.6; FF = 1136; ICG = 84.

Part 2 inputs are rtl/filelist.f and its RTL, constraints/cmac_top.sdc, out/cmac_top.syn.v, and out/cmac_top.syn.sdc. out/cmac_rtl.vcd is the matching 6 ns power workload. The existing Part 2 implementation scripts were preserved.

Final Part 1 checks passed: RTL seeds 1-5, power workload, Conformal equivalence, zero-delay gate simulation, and done/output timing. After copying, this original directory separately passed RTL seed 1, zero-delay gate simulation, and Conformal equivalence. SHA-256 checks confirm its RTL, timing configuration, netlist and VCD match the verified final build.

If RTL changes, regenerate the VCD and synthesis outputs together with make vcd SIM=xrun and CG=1 RETIME=0 FLAT=0 make syn, then run make lec and make gls0 before continuing implementation. Preserve CG=1 when rebuilding this design.

Detailed results: part1/remaining_optimizations.md. Evidence: part1/reports/remaining_20261123/. Original-folder checks and hashes: part1/reports/remaining_20261123/original_folder/. Old files replaced during synchronization were preserved in out/part1_before_sync_20261123/. Raw experiment work directories remain in ../project2-addendum/out/part1_20261123/.

These are synthesis results. Part 2 placement, routing, extracted timing/power and physical verification remain to be completed.

---

# Part 2 status (updated 2026-11-23, Dhruva + Claude)

**2.1-2.3 are done** (floorplan, pins, power grid, placement): runs, screenshots
and the LaTeX write-up. **Jerry owns 2.4 (CTS), 2.5 (route), 2.6 (exploration).**

## Workflow (git replaces SFTP)
- Cluster repo `/vast/projects/radway/ese-5700-fall/djindal/project2` has remote
  `github` = this GitHub repo. Laptop clones push/pull normally.
- Edit scripts on a laptop -> commit + push -> on the cluster (OnDemand epyc
  desktop, tools loaded): `git pull github main` -> `make pnr STAGES="..."` ->
  `bash scripts/collect_pnr.sh <tag>` -> `git commit -m ... && git push github main`.
- `collect_pnr.sh <tag>` copies `out/reports/*` (not syn_*) to `part2/reports/<tag>/`
  and the newest Innovus log to `part2/logs/<tag>.innovus.txt` (.txt because
  .gitignore skips *.log). Databases/GDS stay in `out/` (not in git).
- Only one person runs `make` in the cluster repo at a time (shared `out/`).
- The GitHub repo must stay PRIVATE (netlists/reports name Cadence cells).
  Cadence LEF/lib copies live outside the repo (`Project 2/pdk_local/`).

## scripts/innovus.tcl (what exists)
- Knobs (env vars): `UTIL` (0.70), `AR` (1.0, height/width), `PINPLAN`
  (`flow` = dat West / wt North / out East / clk,rstn South; `west` = all inputs
  West, outputs East). Example: `UTIL=0.8 make pnr`.
- floorplan: `floorPlan -r $AR $UTIL 10 10 10 10`; pins centred, 2 um pitch, M3
  on W/E, M4 on N/S; ring M11/M10 w2 s2 o1; M10 stripe pairs every 40 um; sroute.
  Reports: floorplan.rpt, floorplan_check.rpt, floorplan_pins.rpt, floorplan_pg_short.rpt.
- place: `setDesignMode -process 45`, `place_opt_design`, `addTieHiLo` +
  `refinePlace` (needed: else 671 overlaps). Reports: place_timedesign/,
  place_timing*.rpt, place_check/util/area/density/congestion.rpt.
- **TODO (Jerry): cts, route, finish sections** (+ 3.1 SPEF in finish).
- `scripts/gui_views.tcl`: `innovus -log out/gui`, then `source scripts/gui_views.tcl`;
  `view_floorplan`, `view_place`, `view_modules`, `view_corner`, `view_grid`, `view_fit`.
  Add `view_cts`/`view_route` the same way (`_load cts`). Maps: Layer Control ->
  Overlay (tick its visibility box) -> Density Map / Congestion; hide Net/Route/Instance
  to see congestion tiles.

## Base run results (UTIL 0.70, AR 1.0, PINPLAN flow) - part2/reports/base_place
- Die 203.0 x 199.69 um; core 183.0 x 179.55 um, 105 rows; util 69.9 % -> 70.9 % after place.
- 252 pins legal; PG: 8 ring + 9 stripe wires, 106 follow-pins, 0 shorts.
- Place: 7,251 cells, 23,297 um^2; checkPlace clean; setup WNS +1.001 ns
  (reg2reg +1.001, reg2cgate +5.162, I/O +4.313), TNS 0; eGR overflow 0.00 %/0.00 %,
  est. WL 138 mm on M2-M6 only; density bins max 0.970.
- Genus vs Innovus: reg2reg better (+0.233 -> +1.001, data path 5.564 -> 4.812 ns);
  worst output `done` worse (+4.418 -> +4.313); inputs better.
- IR hand calc (part2/notes/2_2_power_grid.md): 2x Genus power (3 mW, 3.3 mA) ->
  ~3.9 mV VDD+VSS = 0.43 % of 0.9 V (limit 5 % = 45 mV). Recheck with post-route power.
- Max-fanout warnings only on clk / ICG clocks (CTS fixes) and rstn.

## Report
- `part2/part2.tex` (compile on Overleaf: upload the whole `part2/` folder;
  figures from `part2/screenshots/`). Sections 2.1-2.3 written; 2.4-2.6 and the
  CTS/route rows of the stage-timing table are TODO stubs for Jerry.
- Screenshot names so far: p2_1_floorplan, p2_1_pins_zoom, p2_2_power_grid_zoom,
  p2_3_placement, p2_3_placement_modules, p2_3_density_map, p2_3_congestion_map.
  Suggested next: p2_4_clock_tree.png, p2_5_routed.png (+ zooms), and per-run
  exploration shots p2_6_<tag>.png.

## Jerry next steps
1. `git pull` on the cluster (it is at the base_place state; `out/db/place.enc.dat` exists).
2. Write the `cts` section: ccopt targets (skew, transition), `ccopt_design`,
   post-CTS `optDesign -postCTS` and `-postCTS -hold`; reports: clock tree
   (buffers/ICGs/insertion delay/skew), timeDesign setup+hold, report_power share
   of clock network, count of hold-fix cells and on which paths.
3. route (`routeDesign`, `optDesign -postRoute` (+ -hold)), finish (`verify_drc`,
   `verify_connectivity`, `verifyProcessAntenna`, fillers, SPEF via QRC) - keep
   the existing finish outputs. 4. 2.6: 2 more floorplans via UTIL/AR/PINPLAN.
