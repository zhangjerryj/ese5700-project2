# Remaining Part 1 optimizations and verification

Implemented and measured on November 23, 2026. Earlier pipeline, isolation and gating experiments were retained. New measurements below use Genus 23.10 and Xcelium 24.03, the unchanged reference/testbench, one clock, the existing I/O constraints, and per-period RTL power VCDs.

## Arithmetic restructuring (1.4b)

The new eight-lane signed INT8 dot product builds a shared Baugh-Wooley bit heap. It complements the sign-crossing partial products, pools the eight correction constants into 0x40800 modulo 2^19, compresses columns to two rows using 3:2 compressors, then uses one final 19-bit carry-propagate adder. Lane masks are applied before partial-product generation. The standalone variant preserves the three MAC register stages and nine-cycle external latency. The combined arithmetic variant registers the carry-save rows before the final adder and uses isolation, enables and wrapper trimming. All five seeds and the power workload passed for both variants.

The standalone tree is larger and higher power than the baseline at 5.2 ns. Registering its carry-save rows and combining it with isolation, gating and wrapper trimming produces the best measured combined design. A shared partial-product tree does not guarantee a smaller mapped circuit: the explicit radix-2 heap and its enable fan-out can cost more than the synthesis tool multiplier architecture.

## Wrapper trimming (1.4e)

Both input transport stages and both output transport stages were bypassed. The done chain was shortened by two stages, preserving its original two-cycle lead relative to the layer-end output. A separate simulation monitor checked this relation. The external latency falls from nine to five cycles and the design removes 500 flip-flops: 318 input and 182 output/control flops. Interface ports, throughput, active-state logic and top-level valid/metadata alignment are preserved.

## Measurements

FF counts exclude ICG cells. FOM_syn = (area / 0.7) * power_mW * period_ns^2 / 32; lower is better. These are synthesis estimates, not routed sign-off results.

| Variant | Period ns | Area um2 | FF | ICG | WNS ps | Power mW | FOM_syn |
|---|---:|---:|---:|---:|---:|---:|---:|
| combined_trim | 5.2 | 29698.254 | 1608 | 84 | 0.0 | 2.58745 | 92760.2 |
| trim | 5.2 | 57705.318 | 1100 | 0 | 0.0 | 5.56682 | 387776.7 |
| dotprod | 5.2 | 77402.124 | 1600 | 0 | 0.0 | 7.51957 | 702594.2 |
| combined_all | 5.2 | 24533.712 | 1136 | 84 | 1.2 | 1.80100 | 53337.9 |
| combined_trim | 6 | 26334.342 | 1608 | 84 | 251.0 | 1.90561 | 80651.2 |
| combined_trim | 5.5 | 29211.930 | 1608 | 84 | 10.6 | 2.40953 | 95053.9 |
| trim | 4.9 | 72781.362 | 1100 | 0 | 0.0 | 7.56879 | 590460.4 |
| combined_all | 5.5 | 25540.560 | 1136 | 84 | 1.6 | 1.84660 | 63691.4 |
| combined_all | 6 | 22978.638 | 1136 | 84 | 232.8 | 1.47646 | 54525.6 |

Previously saved 5.2 ns comparisons: baseline area 61982.370 um2, 1600 FF, power 5.938 mW; prior combined area 32863.806 um2, 2108 FF, power 2.89868 mW. Adding trimming to that combined design at 5.2 ns reduces area 9.63%, power 10.74%, and FOM 19.33%.

Shortest passing periods below are the shortest tested points in these new runs, not proof of an absolute minimum:
- combined_all: shortest passing 5.2 ns; failing tested periods [].
- combined_trim: shortest passing 5.2 ns; failing tested periods [].
- dotprod: shortest passing 5.2 ns; failing tested periods [].
- trim: shortest passing 4.9 ns; failing tested periods [].

## Selected final design

Selected combined_all at 6 ns: area 22978.638 um2, 1136 FF, 84 ICGs, WNS 232.8 ps, power 1.47646 mW, FOM_syn 54525.6.

Selection minimizes FOM among the tested combined candidates with at least 100 ps synthesis slack. Root RTL and CLK_PERIOD were updated to this candidate; its VCD, netlist and reports were rebuilt together. Original root sources and reports are backed up under out/part1_20261123/final/before_adoption.

## Verification (1.5)

Final root build: seeds 1-5 PASS; power workload PASS; Conformal hierarchical comparison Equivalent; zero-delay gate-level simulation PASS. Exact logs and final metrics are in part1/reports/remaining_20261123/final. The reference RTL and testbench were unchanged.

Reproduce from the repository root with make sim SIM=xrun SEED=N (N=1..5), make vcd SIM=xrun, CG=1 RETIME=0 FLAT=0 make syn, make lec, and make gls0. The selected period is in constraints/cmac_top.sdc. Each source snapshot contains the three changed MAC/wrapper modules. Full experiment work directories remain under out/part1_20261123; experiment scripts are archived under part1/tools/remaining_20261123.

AI assistance: ChatGPT generated the new RTL/experiment scripts and this summary; measured results and PASS/Equivalent claims come from the saved Cadence logs.

Final syn_io_inputs.rpt: MET (4199 ps) Setup Check with Pin u_core/u_active/dat_pre_stripe_st_reg/CK->D
Final syn_io_outputs.rpt: MET (4418 ps) Late External Delay Assertion at pin done
