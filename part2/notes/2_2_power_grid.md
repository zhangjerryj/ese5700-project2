# 2.1 / 2.2 floorplan and power-grid hand sizing (draft, Dhruva + Claude)

Inputs: final Part 1 design (`PART2_START_HERE.md`): CLK_PERIOD 6.0 ns, Genus cell
area 22,979 um^2, workload power 1.476 mW, 1,136 FF, 84 ICG. Library slow corner
0.9 V, 125 C. Technology numbers are from `gsclib045_tech.lef` / `gsclib045_macro.lef`.

## 2.1 Core size

| quantity | value | source |
|---|---|---|
| std-cell row height | 1.71 um | `SITE CoreSite SIZE 0.2 BY 1.71` |
| site width | 0.20 um | same |
| target utilization | 0.70 | first pass; 2.6 explores others |
| core area | 22,979 / 0.70 = 32,830 um^2 | |
| core side (AR 1.0) | sqrt(32,830) = 181 um -> 106 rows | |
| core-to-die margin | 10 um each side (ring needs 1 + 2x(2+2) = 9 um) | |
| die | ~201 x 201 um | confirm from `floorplan.rpt` |

## Pin plan (flow)

159 inputs + clk + rstn, 91 outputs (out_pvld 1, out_mask 4, out_pd 9, out_data 76, done 1).

| edge | pins | count | layer |
|---|---|---|---|
| West | dat_pvld, dat_mask, dat_pd, dat_data | 82 | Metal3 |
| North | wt_pvld, wt_mask, wt_sel, wt_data | 77 | Metal4 |
| East | out_*, done | 91 | Metal3 |
| South | clk, rstn | 2 | Metal4 |

Data and weights enter on two adjacent edges and meet in the MAC array; results
leave on the opposite (East) edge, so the pipeline flows West/North -> East and
no edge carries more than 91 pins (~2 um pitch on a 181 um edge).
Alternative for 2.6: PINPLAN=west (all inputs West, all outputs East).

## 2.2 Power grid

Metal data (LEF `RESISTANCE RPERSQ`):

| layer | dir | R_sq (ohm/sq) | use |
|---|---|---|---|
| Metal1 | H | 0.0736 | follow-pin rails, 0.12 um wide (cell VDD/VSS pins) |
| Metal10 | V | 0.0214 | ring sides + stripes, 2 um wide |
| Metal11 | H | 0.021 | ring top/bottom, 2 um wide |
| Via1..Via7 | | 5 ohm/cut | |
| Via8, Via9 / Via10 | | 0.2 / 0.04 ohm/cut | |

Grid: core ring (M11 H / M10 V, width 2, spacing 2), vertical M10 stripe pairs
every 40 um, M1 rails in every row tied to ring + stripes by `sroute`.

### Current
Use 2x the Genus workload power as margin for the clock tree and wires (Part 2
power is not known yet): P = 3.0 mW, I = P / VDD = 3.0 / 0.9 = 3.3 mA.
Current density J = 3.3 mA / 32,830 um^2 = 1.0e-7 A/um^2.

### Worst static drop (one net; VSS is symmetric, so double it)
A line of length L, resistance r per um, fed at both ends, uniform load i per um:
worst drop at the middle = i r L^2 / 8.

1. **M1 rail between two stripes** (L = 40 um, 0.12 um wide):
   r = 0.0736 / 0.12 = 0.61 ohm/um; i = J x 1.71 um = 1.7e-7 A/um.
   dV = 1.7e-7 x 0.61 x 40^2 / 8 = 0.02 mV.
2. **M10 stripe, ring to ring** (L = 181 um, 2 um wide, collects a 40 um band):
   r = 0.0214 / 2 = 0.011 ohm/um; i = J x 40 = 4.0e-6 A/um.
   dV = 4.0e-6 x 0.011 x 181^2 / 8 = 0.18 mV.
3. **Via stack M1 -> M10** at each rail/stripe crossing: 7 x 5 ohm / ~8 cuts
   + small = ~4.4 ohm; current per crossing = i_rail x 40 um = 6.8 uA -> 0.03 mV.
4. **Ring** (2 um M11/M10, 0.011 ohm/um), pessimistically fed from one point:
   I/2 over a quarter perimeter (~190 um): 1.65 mA x 0.011 x 190 / 2 = 1.7 mV.

Sum per net about 1.9 mV; VDD + VSS about **3.9 mV = 0.43% of 0.9 V**, which is
about 11x under the 45 mV (5%) limit. Even with no stripes at all (rails fed only
from the ring, L = 181 um) the rail term is 0.4 mV, so IR drop is not the
constraint for this small, 1.5 mW block; the stripe pitch is chosen for
redundancy and so every row has a short path to a stripe.

TODO: replace P with Innovus's post-route power estimate and recheck; add a tool
IR check if rail analysis is available on PARCC.
