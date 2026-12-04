# Part 3 handoff (sign-off): read this first

Updated 2026-12-03 night (Dhruva + Claude). Part 3 is due **Tue 2026-12-08 11:59 PM ET**
(report on Gradescope + final dashboard submission). `PART2_START_HERE.md` has the
Part 2 history; this file is the current state.

**Status: the Part 2 design (80% utilization, 6.0 ns) is SIGNED OFF on the official
leaderboard** (team `djjz`, FOM 3.959e4, rank 11 of ~11+). All Part 3 data except the
3.3c correlation refinement exists. Remaining: finish 3.3c, decide on a shorter
period (3.4/FOM), and write the report.

## 1. Workflow (git, no SFTP)

- Cluster repo `/vast/projects/radway/ese-5700-fall/djindal/project2` (remote `github`
  = this repo; `origin` = course starter, already merged incl. the dashboard update).
  Edit on a laptop -> push -> cluster `git pull github main` -> run -> collect -> push.
- `bash scripts/collect_signoff.sh <tag>` copies `out/reports/*` and `out/*.log` into
  `part3/<tag>/` (logs as `.txt`) and stages them. Move old logs aside first
  (`mkdir -p out/old_logs && mv out/*.log* out/old_logs/`) or it grabs stale ones.
- Permissions: both logins are in group `nogroup`; keep `umask 002`.
- Only one person runs `make` in the cluster repo at a time (shared `out/`).

## 2. Flow changes made in Part 3 (all in git)

| File | Change |
|---|---|
| `scripts/innovus.tcl` | Defaults are now the selected design: `UTIL=0.80`, `OUTPITCH=1.8` (East pin pitch). Part 2 70% baseline = `UTIL=0.70 OUTPITCH=2.0`. |
| `scripts/innovus.tcl` | **Power grid moved from Metal10/11 to Metal8/9** (ring M9 H / M8 V, stripes M8). The GPDK `streamOut.map` stops at Metal9/Via8, so M10/M11/Via9/Via10 never reached the GDS: ring + stripes vanished, every row's rails were separate nets -> first LVS **MISMATCH** (24,124 vs 24,026 nets, 99 extra) and 1,001 DRC (soft_check_4/5). Same R_sq (0.0214), IR estimate unchanged. Also `setDesignMode -topRoutingLayer Metal9`. |
| `scripts/innovus.tcl` finish | 3.1: `extractRC` twice: Innovus medium effort -> `out/cmac_top.innovus.spef`, Quantus signoff (`-lefTechFileMap qrc.layermap`) -> `out/cmac_top.spef`; timeDesign after each (`out/reports/finish/extract_{innovus,quantus}`). Course `summaryReport` line merged. |
| `scripts/tempus.tcl` | 3.2: reads lib, `pnr.v`, SDC, Quantus SPEF; propagated clocks; OCV+CPPR; knobs `STA_SI` (default 1), `STA_PROC` (45), `STA_ENGINE` (aae). Writes `sta_summary`, `sta_check_timing`, DRV reports, `sta_{setup,hold}_worst.rpt` (full clock, nets, cell/wire split), top20s, hold top-50, clock skew/latency, metrics, SDF. |
| `scripts/power.tcl` | 3.7: `read_activity_file -scope tb_cmac/dut out/cmac_gls.vcd`, `propagate_activity`, `report_power` (+ `-hierarchy 3`, `-clock_network all`). Echoes the report time stamp with **`Puts`** (plain `puts` is not logged; make submit matches the stamp in the log). |
| `scripts/spef_compare.py` | 3.1: total C of two SPEFs + R/C of named nets. |
| `scripts/collect_signoff.sh` | see above. |
| `part2/explore/util70_base/out/` | the tracked Part 2 70% evidence moved out of `out/` (avoids pull conflicts). |

Full run (~15 min tool time): `make pnr && python3 scripts/spef_compare.py out/cmac_top.innovus.spef out/cmac_top.spef > out/reports/spef_compare.rpt && make sta && (make gls_power 2>&1 | tee out/gls_power.log) && make power; make drc; make lvs`
Submit: `make submit TEAM=djjz` then `tools/p2-submit gpdk045 <tarball>`; `tools/p2-submit status`
lists only queued/running/failed; finished entries go to the dashboard leaderboard.

## 3. Results (design: 80%, 6.0 ns) -- evidence in `part3/p3_v2/`, `part3/p3_si/`, `part3/p3_gls/`

| Item | Value | Source |
|---|---|---|
| Core area | 28,745.442 um^2 (169.8 x 169.29 um core), die 189.8 x 189.43 | `summary.rpt`, `floorplan.rpt` |
| Tempus (SI off) setup / hold WNS | +0.841 / +0.171 ns, TNS 0, 0 violating, 0 DRV | `p3_v2/reports/sta_metrics.txt` |
| Tempus (SI on) setup / hold WNS | +0.741 / +0.170 ns | `p3_si/reports/sta_metrics.txt` |
| Innovus post-route WNS, Innovus-extract vs Quantus SPEF | +0.763 vs +0.734 ns | `finish/extract_*/setup.summary.gz` |
| DRC (Pegasus) | **0** | `drc.sum` |
| LVS | **MATCH** | `lvs.rpt` |
| Power (SDF GLS workload) | **1.224 mW**, 9,587/9,587 nets annotated | `signoff_power.rpt`, `logs/power.log1.txt` |
| FOM | 28,745 x (1.224 x 6/32) x 6 = **3.96e4** (E_MAC 0.230 pJ) | dashboard agrees |

**3.1 extraction** (`p3_v2/reports/spef_compare.rpt`, `spef_compare_worstpath.rpt`):
total net C Innovus 14.004 pF vs Quantus 14.613 pF (**+4.35%**), 9,554 nets each.
Worst-path nets (Innovus -> Quantus): `u_core/dat0_actv_pvld[7]` 7.017 -> 7.269 fF,
47.8 -> 46.0 ohm; `u_core/u_mac_3/FE_OFN520_beat` 9.728 -> 9.885 fF, 74.3 -> 71.1 ohm;
`u_core/u_mac_3/n_1833` 3.733 -> 3.897 fF, 32.0 -> 30.3 ohm. C differs more (+2..4%)
than R (-4..5%) and matters more: these nets are short and cell-load dominated, so
delay tracks C; Quantus C costs ~29 ps of setup slack (Innovus 0.763 -> 0.734).

**3.2 STA**: worst setup path (SI off) `u_core/u_active/dat_actv_pvld_reg0_reg[0]` ->
AND/BUF/AND fan-out -> 11 full adders in `u_mac_3` -> `u_mac_3/sum_q1_reg[10]/D`;
arrival 5.360, required 6.201 (setup 0.121, uncertainty 0.050, capture clock 0.373),
slack +0.841. **Wire delay is ~0**: every pin-to-pin wire hop adds <= 1 ps, so >99% is
cell delay (sum the `Delay` column on input pins in `sta_setup_worst.rpt` for the exact
fraction). Worst hold (`sta_hold_worst.rpt`): `u_active/dat_pre_data_reg[15]/Q` ->
`u_active/dat_actv_data_reg0_reg[15]/D`, back-to-back flops with no logic; arrival
0.591, required 0.420 (capture clock 0.356 + hold 0.044 + uncertainty 0.020), slack
+0.171: clk->Q alone covers the hold requirement, so no hold buffers were needed. `check_timing`: 85 `uncons_endpoint` = the
84 ICG `SE` pins (tied by 84 TIELO) + 1 flop `RN` (tied by the 1 TIEHI): constant
pins, not timing paths (Tempus does not treat tie-cell outputs as constants); plus
`no_drive` on `clk` (provided SDC). Explain in 3.2a; do NOT add case analysis
(forbidden). 3.2c (fast corner 1.1 V / 0 C): data gets much faster while hold
requirement stays similar -> the shortest reg->reg paths fail hold first: the
`u_active/dat_pre_data -> dat_actv_data_reg*` and `in_dat_pd_d1 -> in_dat_pd_d2`
back-to-back flops with no logic (top of `sta_hold_top50_summary.rpt`, +0.171..0.174); want hold margin >= ~50-100 ps or a fast-corner
check before tape-out.

**3.6 GLS** (`part3/p3_gls/`): seeds 1, 2 PASS at 6.0 ns. Period sweep: 5.4 / 5.2 / 5.1
PASS, **5.0 FAIL** (2 mismatches), 4.8 FAIL (101). First failure at 5.0 ns:
`$setuphold` on **`u_mac_3/sum_q1_reg[10]`** (D 112 ps before CK, needs 121 ps):
exactly the STA worst endpoint. STA limit = 6.0 - (0.841 + 0.050) = 5.11 ns; GLS
survives 5.1 because the workload rarely sensitizes the full worst path (only 2 beats
fail at 5.0). GLS fails at/below the STA limit, never above: consistent.

**3.7 power** (`signoff_power*.rpt`): total 1.224 mW = internal 0.728 + switching
0.495 + leakage 0.0005. Groups: combinational 0.827 (67.5%), sequential 0.286 (23.4%),
clock combinational 0.034 + clock sequential 0.078 -> **clock network 0.112 mW (9.1%)**.
By hierarchy: u_mac_0..3 0.237 / 0.230 / 0.238 / 0.252 mW (19-21% each, 78% total),
u_active 0.161 (13.2%), u_rt_out ~0. Comparisons: Part 1 Genus 1.476 mW (RTL VCD, no
clock tree, wire-load estimates); Part 2 zero-delay routed 0.991 mW; this SDF-timed
run is +23% over zero-delay (switching 0.393 -> 0.495, internal 0.597 -> 0.728) because
real delays create glitches in the adder trees.

## 4. Leaderboard / 3.3

| Submission | Official setup / hold WNS | Our STA setup / hold | TNS / NVP | DRV / DRC / LVS | Signed off |
|---|---|---|---|---|---|
| 1: Dec 3 7:30 PM, `submit-djjz-20261203-193024` (SI off) | +0.828 / +0.171 | +0.841 / +0.171 | 0 / 0 both | 0 / 0 / MATCH | yes |

Official flow (dashboard text): Quantus extraction (their own, from our DEF; per a
`setup.tcl` comment their `signoff.sh` reads our LEF_FILES/QRC_TECH), **SI-aware
Tempus**, pristine SDC. Our refinement experiments (`make sta` with env knobs):

| Our setting | Setup WNS | vs official +0.828 | Hold |
|---|---|---|---|
| SI off (submitted) | +0.841 | +13 ps optimistic | +0.171 (0) |
| SI on (aae) | +0.741 | -87 ps pessimistic | +0.170 |
| SI on, `-process 45` | +0.741 | no change | +0.169 |
| SI on, default engine | +0.741 | no change | +0.169 |
| SI off, aae | +0.841 | no change | +0.171 |

SI costs ~100 ps in our run, with **0 ps crosstalk delta on the worst path's stages**:
the loss is slew degradation (every cell 2-4% slower) plus a slightly different path.
The official SI-aware number costs only 13 ps, so the remaining difference is almost
certainly **extraction** (their standalone Quantus vs our Innovus-invoked Quantus:
coupling-cap thresholds / settings). The 33 nets "missing from SPEF" are
`UNCONNECTED*` dangling outputs (harmless). **3.3c is not yet within 10 ps.** Next
experiments: (a) extract with standalone Quantus like the official flow, or (b) vary
`setExtractRCMode -coupling_c_th / -relative_c_th / -total_c_th` and see how SI WNS
moves; keep each change + its effect for the report (3.3c asks for that list).
`scripts/sta_metrics.tcl` must stay unmodified. Decide the default `STA_SI` for the
final submission (closest so far: SI off, 13 ps).

## 5. Leaderboard context and the period decision (3.4 / 3.8)

Top teams: FOM 1.04e4-2.5e4 at T = 2.0-3.25 ns with similar area (20-36k um^2) and
E_MAC (0.18-0.35 pJ). Ours: 3.96e4 at 6.0 ns. FOM = A x E_MAC x T, so the period is
the gap. Options:
- **Cheap:** set `CLK_PERIOD` to ~5.2 ns in the SDC, rerun the full flow + sign-off
  (~15 min tool time). GLS passes at 5.1 with the current layout and Innovus will
  re-optimize for the new target; expect ~13% better FOM. Leave margin (official setup
  is 13 ps worse than ours; their SI). Report it as the period change (3.4 says to say so).
- **Big:** deeper pipelining (RTL + resynthesis + full flow) to reach 2-3 ns. Large risk
  with the deadline; Part 1 territory.
Every submission needs a row in the 3.3 table (ours vs official).

## 6. Report: `part3/part3.tex` is WRITTEN (Dhruva + Claude)

All of 3.1-3.8 is drafted from the data above (compile on Overleaf; no figures needed).
Red `\todo{}` markers left for Jerry, all tied to the two remaining tasks:
1. Contributions row (Jerry's part).
2. 3.3: row "2: final submission" in the leaderboard table; the paragraph after the
   refinement table: his extraction/STA experiments, each with its effect, and the
   final <=10 ps result (or why not).
3. 3.4 and 3.8: only if CLK_PERIOD changes: add the iterations, update FOM.
If the final design changes (period), re-run the full flow, then update the numbers
in 3.1-3.8 that come from the new reports (same file names, new `part3/<tag>/`).

**Jerry's remaining tasks:** (a) 3.3c correlation to within 10 ps, (b) the final
dashboard submission (`make submit TEAM=djjz` + `tools/p2-submit`), optionally at a
shorter period, (c) fill the TODOs above.

### Original checklist (all covered in part3.tex)

3.1 extraction table + why C matters; 3.2 summary/DRV/check_timing (explain the 85 tie
pins), both path breakdowns, wire fraction, 3.2c corner discussion; 3.3 table + largest
difference (SI/extraction) + refinement list; 3.4 iterations (none needed at 6 ns;
period change if done); 3.5 DRC 0 / LVS MATCH summaries + the Metal10/11 story (first
LVS mismatch, 1,001 DRC); 3.6 GLS transcripts + failing period vs STA; 3.7 power
breakdown + Part 1/Part 2 comparison; 3.8 metrics + FOM vs baseline and Part 1,
what limited the design (6 ns period; MAC adder chain ~4.7 ns of cell delay).
Screenshots still needed if wanted: final routed layout with the M8/M9 grid.
AI-use disclosure line on every drafted section.
