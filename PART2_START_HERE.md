# Part 2 starting point

Use this original project2 directory for Part 2. The final Part 1 design, constraints, generated netlist, power VCD and evidence have been synchronized here from project2-addendum.

Final architecture: shared signed dot-product bit heap, carry-save pipeline, operand isolation, clock gating, and trimmed input/output transport stages. External latency is five cycles and throughput remains one beat per cycle.

CLK_PERIOD = 6 ns; synthesis WNS = 232.8 ps; area = 22978.638 um2; power = 1.47646 mW; FOM_syn = 54525.6; FF = 1136; ICG = 84.

Part 2 inputs are rtl/filelist.f and its RTL, constraints/cmac_top.sdc, out/cmac_top.syn.v, and out/cmac_top.syn.sdc. out/cmac_rtl.vcd is the matching 6 ns power workload. The existing Part 2 implementation scripts were preserved.

Final Part 1 checks passed: RTL seeds 1-5, power workload, Conformal equivalence, zero-delay gate simulation, and done/output timing. After copying, this original directory separately passed RTL seed 1, zero-delay gate simulation, and Conformal equivalence. SHA-256 checks confirm its RTL, timing configuration, netlist and VCD match the verified final build.

If RTL changes, regenerate the VCD and synthesis outputs together with make vcd SIM=xrun and CG=1 RETIME=0 FLAT=0 make syn, then run make lec and make gls0 before continuing implementation. Preserve CG=1 when rebuilding this design.

Detailed results: part1/remaining_optimizations.md. Evidence: part1/reports/remaining_20261123/. Original-folder checks and hashes: part1/reports/remaining_20261123/original_folder/. Old files replaced during synchronization were preserved in out/part1_before_sync_20261123/. Raw experiment work directories remain in ../project2-addendum/out/part1_20261123/.

These are synthesis results. Part 2 placement, routing, extracted timing/power and physical verification remain to be completed.
