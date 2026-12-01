# 2.1 / 2.3 results so far (base run: UTIL 0.70, AR 1.0, PINPLAN flow)

Sources: `part2/reports/base_place/` (floorplan.rpt, place_util.rpt, place_check.rpt,
place_timedesign/place.summary.gz, place_congestion.rpt, place_density.rpt).

## Floorplan (2.1)
- Die 203.0 x 199.69 um; core 183.0 x 179.55 um (box 10.0,10.07 - 193.0,189.62), 105 rows.
- Cells 6,501, cell area 22,979 um^2 -> core utilization 69.9 % after floorplan.
- Pins: 252, all legal (centred, 2 um pitch; clk/rstn 20 um apart on South).
- Power: ring 8 wires (M11/M10, 2 um), 9 M10 stripe wires, 106 follow-pin rails, 0 PG shorts.

## Placement (2.3), ideal clocks
| metric | value |
|---|---|
| utilization / density | 70.9 % (tie cells + opt buffers added ~1 %) |
| checkPlace | no violations (after refinePlace for 85 tie cells) |
| setup WNS / TNS (all) | +1.001 ns / 0 |
| reg2reg / reg2cgate / default (I/O) WNS | +1.001 / +5.162 / +4.313 ns |
| routing overflow (early global route) | 0.00 % H, 0.00 % V; no hotspots |
| density bins > 0.75 | 60 / 121 (11x11 bins); none above 1.0 |
| DRVs | max_tran 0, max_cap 0; max_fanout only on clk / ICG clock nets (CTS fixes) and rstn |

## Genus vs Innovus WNS
| path | Genus (final, 6 ns) | Innovus place | change |
|---|---|---|---|
| worst reg2reg: u_active/dat_actv_pvld_reg0 -> u_mac_*/sum_q1_reg[10] | +0.233 ns (u_mac_3) | +1.001 ns (u_mac_2) | better |
| output: rt_out/done_q_reg -> done | +4.418 ns | +4.313 ns | worse by 0.105 ns |
| input: dat_pvld -> active/dat_pre_stripe_st | +4.199 ns | (check in place_default.tarpt) | |

Why: Genus stops optimizing once the 6 ns constraint is met, so its worst path
sits close to zero slack by design; `place_opt_design` upsizes and rebuffers with
real cell locations and is not limited to "just meet". The I/O paths get worse
because they now include real wire from the boundary pins (pins on the die edge,
registers placed inside) and the pin load, which Genus's wire-load model did not
see. Clock is still ideal, so skew/insertion delay are not in these numbers yet.
