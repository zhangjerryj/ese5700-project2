# Project 2 current context: completed Part 2 and Part 3 handoff

Updated: December 2, 2026. Team: Jerry Zhang and Dhruva Jindal.

This replaces the earlier handoff that stopped at Sections 2.1-2.3. It records the completed Part 2 report, evidence reviewed in the conversation, and remaining synchronization/sign-off work. It is not a claim that every file in the laptop clone or every cluster script has been inspected.

## 1. Current state

- Part 2 implementation and the report cover floorplanning, power distribution, placement, CTS, routing, and three floorplan experiments.
- The selected implementation is the **80% target-utilization run at a 6 ns clock period**. The original top-level run is the 70% baseline.
- Jerry reported uploading the PDF. The final revised **18-page PDF** was subsequently checked for all four requested additions: timing explanations, hold-path evidence, literal physical-check summaries, and qualified power/annotation analysis.
- Final verified PDF filename: `ESE_5700_Project_2__Part_2_Physical_Design_of_the_NVDLA_MAC_Array(3).pdf`. Other PDFs and TeX copies may be older.
- Part 3 sign-off has **not been established as complete**: Quantus/Tempus correlation, Pegasus DRC/LVS, SDF simulations/power, and dashboard submissions remain to be verified/performed.
- The selective Part 2 commit was pushed from PARCC to **`part2-parcc`**, integrated on the laptop, and successfully pushed to GitHub **`main` at commit `24b1188`**. The source/evidence synchronization is complete. A later documentation commit may advance `main` beyond this recorded synchronization point.
- A full backup of every generated file is no longer requested. Jerry explicitly does **not** want GitHub's newer Markdown documents copied onto PARCC; perform the integration on the laptop, not in the PARCC working folder.
- Jerry asked to leave significant-figure formatting alone.

### Submission clarification

The professor's December 1 EdStem replies, supplied by Jerry, moved the first dashboard/tarball submission to **December 8**. Part 2 required the PDF on Gradescope on December 1. These updates supersede the older conflicting handout wording. The Part 3 handout deadline is December 8, 11:59 PM Eastern.

The Part 2 report does not freeze the implementation. Further permitted optimizations can be evaluated for Part 3 and included in the final verified submission.

## 2. Locations and synchronization

| Purpose | Location |
|---|---|
| Shared PARCC working repository | `/vast/projects/radway/ese-5700-fall/djindal/project2` |
| PARCC account / observed host | `jerryjz` / `epyc-2-12` |
| GitHub repository | `https://github.com/zhangjerryj/ese5700-project2` |
| Laptop clone | `C:\Users\KarpT\OneDrive\Documents\Academic\Classes\Fall 2026\ESE 5700\Project 2\ese5700-project2` |
| This handoff | `PART2_START_HERE.md` (already linked by `README.md`) |
| Baseline reports | `out/reports/` |
| 75% experiment | `part2/explore/util75.1EqscQ/` |
| 80% experiment | `part2/explore/util80.gHbRfI/` |
| Selected run's finished reports | `part2/explore/util80.gHbRfI/out/reports/finish/` |

Before synchronization, the laptop `scripts/innovus.tcl` was stale and lacked the CTS/route/finish implementations. After the successful merge, a focused read of the laptop script confirmed actual CTS, post-route optimization, and finish-check commands. Some old `TODO(2.4)`/`TODO(2.5)` comment labels remain above implemented code; those labels alone do not mean the steps are missing. The selected 80% script also contains the 1.8 um output-pin setting. The Part 3 extraction TODO remains. This focused inspection is not a complete executable-flow audit.

Likewise, the laptop has several report/Overleaf copies. The final verified TeX must be identified by its content, not just its filename. It includes all four additions described in Section 8 below.

### PARCC Git state before the selective commit (historical)

```text
main...github/main [ahead 1]
 M scripts/innovus.tcl
?? part2/explore/
?? part2/hold_fix_evidence.txt
```

Other untracked items included temporary timing/RC files, geometry reports, an antenna LEF, a pre-CTS script backup, and `voltus_power_missing_netnames.rpt`. Generated `out/`, tool databases, VCDs, and most `*.log` files are ignored.

### Successful branch push and laptop integration

Jerry subsequently committed the selected Part 2 files. A push to `main` authenticated but was rejected with `fetch first`, because GitHub has commits absent from PARCC. To avoid checking GitHub's Markdown files into the PARCC working folder, the chosen workflow was to push to a separate branch and integrate on the laptop.

Observed successful command:

```bash
git push https://zhangjerryj@github.com/zhangjerryj/ese5700-project2.git HEAD:part2-parcc
```

Observed result:

```text
Writing objects: 100% (1639/1639), 6.85 MiB, done.
* [new branch] HEAD -> part2-parcc
```

This proves that the committed history reached `part2-parcc`; it does not prove that every intended artifact was committed. Pushing `HEAD:part2-parcc` does not rename the local PARCC branch, which was `main`.

The laptop initially reported a clean `main...origin/main` working tree with `origin` pointing to the GitHub repository. Jerry then supplied the integration output and a successful `git push origin main`:

```text
778 files changed, 27581 insertions(+)
To https://github.com/zhangjerryj/ese5700-project2.git
   02775e7..24b1188  main -> main
```

The uploaded terminal output contained no conflict/error lines. Subsequent direct reads of the laptop confirmed the updated main and 80% Innovus scripts are present. The code/evidence merge and push are complete; do not repeat them as if they were still pending. No GitHub Markdown files were downloaded into the PARCC working folder by these operations. All integration was performed on the laptop.

The PARCC Git installation does not support `git restore`. If unstaging is actually needed in future, use `git reset HEAD -- .`, which preserves working files. Jerry clarified that nothing had been staged at the earlier reset discussion, so no reset was needed then.

A personal access token appeared in the conversation. Revocation and replacement were advised; whether that was completed was not confirmed. Never copy the credential into documentation, commands, or logs. Only enter a replacement at an authentication prompt.

Remote settings supplied by Jerry:

```text
github https://jindaldhruva@github.com/zhangjerryj/ese5700-project2
origin /vast/projects/radway/ese-5700-fall/radway/project2-starter.git
```

Use the GitHub destination for project backups; `origin` is the course starter repository. The explicit username in the shared GitHub remote is Dhruva's. A push URL containing Jerry's username can use Jerry's credentials without changing that shared setting. Never put a token in a command, file, or this document.

The working folder was approximately 705 MB; the supplied search found no individual regular files larger than 100 MiB. This is not a reason to track every generated artifact.

Only one teammate should run commands that regenerate the shared `out/` at a time. Preserve the 70/75/80 run distinction. Keep the repository private and preserve the existing separation of technology libraries from project sources.

## 3. Final Part 1 starting design

Architecture: shared signed dot-product bit heap, carry-save pipeline, operand isolation, clock gating, and trimmed transport stages. External latency is five cycles; throughput remains one beat per cycle.

| Metric | Final synthesis result |
|---|---:|
| Clock period | 6 ns |
| Setup WNS | +0.2328 ns |
| Cell area | 22,978.638 um^2 |
| Power | 1.47646 mW |
| Cell count | 6,501 |
| Flip-flops | 1,136 |
| Integrated clock-gating cells | 84 |

Previously recorded checks passed: RTL seeds 1-5, power workload, Conformal equivalence, and zero-delay gate-level simulation. The original project directory was also checked after the final Part 1 synchronization.

Inputs: `rtl/filelist.f`, its RTL, `constraints/cmac_top.sdc`, `out/cmac_top.syn.v`, `out/cmac_top.syn.sdc`, and matching `out/cmac_rtl.vcd`.

If RTL changes, regenerate matching activity/netlist outputs and rerun verification. The recorded final synthesis settings are **CG=1, RETIME=0, FLAT=0**. Older 5.2 ns/large-area experimental synthesis numbers are not this final baseline.

## 4. Floorplan, placement, and CTS

Baseline target utilization: 0.70; aspect-ratio parameter: 1.0; pin plan: flow (data west, weights north, outputs east, clock/reset south).

- Baseline core: approximately 183.0 by 179.55 um; reported core area 32,857.65 um^2.
- Original floorplan record: die 203.0 by 199.69 um, 105 rows, 252 legal pins.
- Power ring: M11/M10, width/spacing/offset 2/2/1 um. M10 stripe pairs at 40 um pitch; follow-pin rails.
- Baseline pin pitch: 2.0 um. The selected 80% experiment reduces **output pin pitch to 1.8 um**; do not describe every pin as 1.8 um.
- Placement after tie-cell insertion/refinement: 7,251 cells, approximately 23,297 um^2 cell area, 70.9% utilization, clean placement check.
- Placement setup WNS +1.001 ns, TNS 0. Early global-route overflow 0% horizontally and vertically.
- Earlier hand IR estimate used about 3 mW and gave approximately 3.9 mV combined supply drop (0.43% of 0.9 V), below the stated 5% criterion. This is a hand estimate, not sign-off IR analysis.

### CTS decision and results

Tools: Innovus 23.10-p003_1; Genus 23.10-p004_1. Analysis is named `view_tt`, but the actual library/corner configuration must be read; the view name alone does not establish a typical corner.

The flow used `clock_opt_design` after `ccopt_design -cts` produced the PODv2/IMPCCOPT-2440 issue. Selected clock-tree max fanout: 32, compared with the earlier default 100.

| CTS metric | Selected fanout-32 result |
|---|---:|
| Clock buffers / ICGs | 18 / 84 |
| Early / late skew | approximately 33 / 32 ps |
| Skew target | 50 ps |
| Insertion delay min / max / average | approximately 334 / 367 / 357 ps |
| Trunk / leaf slew | approximately 92 / 96 ps |
| Slew target | 100 ps |
| Clock cell area, including ICGs | 624.834 um^2 |
| Clock wire length | 5,106.24 um |
| Clock capacitance | 0.770 pF |

Count ICGs separately from clock buffers. The earlier fanout-100 result had about 71 ps skew and seven clock buffers.

## 5. Timing evidence and explanations

The worst setup path at placement, post-CTS, and post-route has the same endpoints:

- Launch: `u_core/u_active/dat_actv_pvld_reg0_reg[0]/Q`
- Capture: `u_core/u_mac_2/sum_q1_reg[10]/D`

All values below are ns. Data delay includes clock-to-Q and excludes launch-clock insertion delay.

| Stage | Launch clock | Capture clock | D arrival | Data delay | Setup requirement | Setup WNS |
|---|---:|---:|---:|---:|---:|---:|
| Placement | 0 | 0 | 4.812 | 4.812 | 0.137 | +1.001 |
| Post-CTS | 0.353 | 0.364 | 5.161 | 4.808 | 0.115 | +1.038 |
| Post-route | 0.359 | 0.361 | 5.173 | 4.814 | 0.115 | +1.023 |

Period is 6 ns; setup uncertainty is 0.050 ns.

- Placement to CTS: improvement of 37 ps = 22 ps smaller setup check + 11 ps favorable capture-minus-launch clock skew + 4 ps shorter data delay.
- CTS to route: degradation of 15 ps = 9 ps less favorable clock skew + 6 ps longer data delay.
- Use these measured contributions instead of a generic "combined changes" explanation.

Sources:

```text
out/reports/place_timedesign/place_all.tarpt.gz
out/reports/cts_fanout32_after_setup/cmac_top_postCTS_all.tarpt.gz
out/reports/cts_fanout32_after_setup/setup_all.tarpt.gz
out/reports/route_after_opt/cmac_top_postRoute_all.tarpt.gz
```

The two post-CTS reports agree on +1.038 ns.

### Why no hold buffers were needed

Baseline worst hold path:

- Launch: `u_core/u_active/dat_pre_data_reg[3]/Q`
- Capture: `u_core/u_active/dat_actv_data_reg0_reg[3]/D`
- Launch/capture clock arrivals: 0.362/0.364 ns.
- Clock-to-Q: 0.228 ns; reported data-net delay rounds to 0.000 ns.
- Hold requirement: 0.035 ns; uncertainty: 0.020 ns.
- Required/arrival times: 0.419/0.590 ns; reported slack: **+0.171 ns**.

The clock-to-Q delay alone exceeds the hold requirement plus uncertainty and adverse clock skew:

```text
0.228 - [0.035 + 0.020 + (0.364 - 0.362)] = +0.171 ns
```

The data arrives late enough without adding data-path buffers. The clock-tree buffers visible in this path are not hold-fix data buffers.

Source: `out/reports/route_after_opt/cmac_top_postRoute_all_hold.tarpt.gz`.

Exact baseline log evidence, `out/gui_route.log`, supplied line 2746:

```text
*** Hold timing is met. Hold fixing is not needed
```

The selected 80% run has a different worst hold path:

- `u_core/in_dat_pd_d1_reg[2]/Q` to `u_core/in_dat_pd_d2_reg[2]/D`.
- Launch/capture clock arrivals: 0.352/0.367 ns.
- Clock-to-Q 0.235 ns; hold check 0.034 ns; uncertainty 0.020 ns.
- Arrival/required times 0.588/0.421 ns; **reported slack +0.166 ns**.
- Independently rounded displayed terms do not reproduce the reported slack exactly; preserve the tool's +0.166 ns result.

Source: `part2/explore/util80.gHbRfI/out/reports/finish/hold_all_hold.tarpt.gz`.

## 6. Routing, physical checks, and exploration

| Target utilization | Core area (um^2) | Actual functional utilization | Routed wire length (um) | Setup WNS (ns) | Hold WNS (ns) | Power (mW) |
|---|---:|---:|---:|---:|---:|---:|
| 70% baseline | 32,857.65 | 71.300% | 137,600 | +1.023 | +0.171 | 0.99083 |
| 75% | 30,663.04 | 76.706% | 140,700 | +1.085 | +0.172 | 1.00222 |
| 80%, selected | 28,745.44 | 81.489% | 136,600 | +1.023 | +0.166 | 0.99129 |

All three were reported with zero hold-fix insertions and clean physical checks. The exploration congestion values in the report are post-CTS early-global-route overflow; do not relabel them as post-route measurements.

The selected 80% run reduces core area by approximately 12.52% relative to 70%, with negligible power change (approximately +0.046%). Area-times-power improves by approximately 12.47% at the same clock period.

The finished 80% layout has 6,073 fillers, increasing instances from 7,355 to 13,428, with no unplaced cells. Functional utilization and utilization including fillers are different quantities.

### Literal check results that were actually supplied

Directory: `part2/explore/util80.gHbRfI/out/reports/finish/`.

| Report | Exact result line |
|---|---|
| `drc.rpt` | `No DRC violations were found` |
| `connectivity.rpt` | `Found no problems or warnings.` |
| `antenna.rpt` | `No Violations Found` |

Baseline `out/reports/route_after_opt/drc.rpt` and `connectivity.rpt` contain the same corresponding clean lines. A baseline antenna report from that exact directory was not supplied; do not invent its filename or quote.

These are the Innovus Part 2 checks, not proof that the Part 3 Pegasus sign-off DRC/LVS requirements have been completed.

## 7. Power and the VCD annotation discrepancy

VCD means Value Change Dump: simulation signal values and transitions used to estimate switching activity. Coverage means matching design nets to activity data; it does not mean every net toggles.

| Power component | Synthesis (mW) | Routed 70% baseline (mW) |
|---|---:|---:|
| Internal | 0.600365 | 0.59707427 |
| Switching | 0.875557 | 0.39321320 |
| Leakage | 0.000532556 | 0.00054194 |
| Total | 1.47646 | 0.99082942 |

Synthesis source: `out/reports/syn_power.rpt` using `out/cmac_rtl.vcd`. Its units are W; the table converts them to mW.

Routed source: `out/reports/route_power/power_total.rpt` using `out/cmac_route.vcd`. Its units are already mW.

Approximately 99% of the reported total-power decrease is accounted for by the switching-power component. Internal power barely changes. The data does not isolate a physical-optimization power saving: the runs use different RTL versus gate-level activity/netlist and capacitance models.

### Coverage evidence

The routed power report header says `0/9533 = 0%`. However, the actual `out/power70.log` records:

```text
<CMD> read_activity_file -reset
<CMD> read_activity_file -format VCD -scope tb_cmac/dut out/cmac_route.vcd
Names in file that matched to design: 36050/50058
Unique nets matched/Total nets: 9533/9533 = 100%
Total annotation coverage for all files of type VCD: 9533/9533 = 100%
Percent of VCD annotated nets with zero toggles: 101/9533 = 1.05948%
<CMD> propagate_activity
```

Activity propagation also reports primary inputs 161/161, flop outputs 1249/1249, and total nets 9533/9533.

The log subsequently invokes:

```text
dump_unannotated_nets -type vcd -file out/reports/route_power/vcd_annotation_check.rpt
report_power -outfile out/reports/route_power/power_total.rpt
```

The VCD-specific annotation report contains:

```text
# Annotation results: 9533/9533 = 100%
```

The import log and separate check support full VCD annotation. The contradictory power-header field remains a reporting inconsistency of undetermined cause; do not claim a proven tool bug or claim all activity was defaulted.

Baseline clock power is about 0.1104 mW, 11.14% of total. Clock period is 6 ns (166.667 MHz); the reported 333.333 MHz toggle rate counts both edges.

These Part 2 power estimates use zero-delay gate-level activity. SDF-annotated power belongs to Part 3.

## 8. Final Part 2 report verification

The final 18-page PDF contains:

- Page 11: measured placement/CTS/route timing-change explanations.
- Pages 13-14: baseline and selected-run worst hold paths, hold-margin calculation, and the tool log showing no hold fixing.
- Page 15: literal DRC, connectivity, and antenna result lines.
- Page 16: VCD import/annotation evidence and synthesis-versus-route power breakdown.
- Pages 17-18: three-run comparison and selected 80% final layout.

The verified revised TeX was 36,618 bytes in the saved workspace copy, with SHA-256:

```text
31b42011693c6ef7e68d72297b7d79a9a37b631edc9156a13a3ec6f314425117
```

Line-ending changes can change the hash without changing the content. Use the four substantive additions to distinguish revised source from an older `part2.tex`. Preserve its screenshot references. Do not assume the root laptop `part2/part2.tex` or the nested Overleaf export is already the verified revision.

The user's "uploaded" message is the submission-status evidence; no independent Gradescope receipt was inspected.

## 9. What to preserve in GitHub

Keep the necessary reproducible inputs and reviewable evidence:

- Current RTL/file list, constraints, Makefile, and completed flow/helper scripts.
- The latest report TeX/PDF and the screenshots it references.
- This context document and useful design notes.
- Reports from the baseline, 75%, and 80% runs.
- Logs showing the actual commands and results, especially `out/gui_route.log`, `out/power70.log`, and corresponding experiment logs.
- Per-experiment scripts/configuration needed to reproduce utilization and pin-pitch changes.
- `part2/hold_fix_evidence.txt`, if it contains the collected evidence.

Leave regenerable Innovus/simulation databases, waveform files, temporary RC/timing caches, editor backups, and technology-library copies out of the ordinary Git commit. Preserve useful checkpoints on PARCC; excluding them from Git does not mean deleting them.

The existing `scripts/collect_pnr.sh <tag>` copies non-synthesis reports from top-level `out/reports/` into `part2/reports/<tag>/` and copies the newest `out/innovus.log*` to a `.txt` evidence log. It stages those copies. Important limitations:

1. It does not automatically collect the exploration directories.
2. It does not collect the relevant `gui_route.log` or `power70.log`.
3. It deliberately skips synthesis reports, so copy `syn_power.rpt` separately for the comparison.
4. Broad `*.log` ignore rules can still omit nested report logs. Preserve specific useful logs explicitly or with a `.txt` destination.

A prior response suggested `git add -f -A .` when Jerry asked for all files. **That is no longer the desired scope.** Jerry clarified that he had not run it before the selective staging instructions were supplied.

The subsequent staging commands selected `scripts/innovus.tcl`, `part2/hold_fix_evidence.txt`, each exploration run's Makefile/scripts/constraints, and explicitly force-added the ignored reports and relevant logs. These kept the existing report paths rather than copying them through `collect_pnr.sh`. The selected evidence paths were:

```text
out/reports/
out/gui_route.log
out/power70.log
part2/explore/util75.1EqscQ/out/reports/
part2/explore/util75.1EqscQ/out/innovus.log
part2/explore/util75.1EqscQ/out/route_power_sim.log
part2/explore/util75.1EqscQ/out/power75.log
part2/explore/util80.gHbRfI/out/reports/
part2/explore/util80.gHbRfI/out/innovus.log
part2/explore/util80.gHbRfI/out/route_power_sim.log
part2/explore/util80.gHbRfI/out/power80.log
part2/explore/util80.gHbRfI/out/final80_gui.log
part2/explore/util80.gHbRfI/innovus.log
```

The branch push and subsequent laptop-to-main integration are confirmed above. Do not repeat the completed PARCC commit or laptop merge unnecessarily. The collected report directories include many small per-stage tool reports/logs, and the experimental script snapshots include some `.before_*` backups; they are not a full copy of the 705 MB working directory. No cleanup or history rewriting was requested after the successful push.

## 10. Part 3 plan and constraints

Start from a preserved copy/checkpoint of the selected 80% routed design. The top-level `out/` results discussed above are the 70% baseline; verify which netlist/layout/constraints feed each sign-off job.

Previously reviewed handout requirements:

1. Quantus extraction and comparison with Innovus parasitics (total capacitance and a worst-net RC example).
2. Tempus setup/hold analysis in the specified single slow corner, with WNS/TNS, DRVs, complete timing constraints, and worst-path/cell/wire-delay discussion.
3. Initial and final dashboard submissions; compare own and official timing. The reviewed handout specifies setup/hold WNS agreement within 10 ps.
4. Close official setup/hold violations; re-extract and rerun relevant checks after physical changes.
5. Pegasus DRC with zero violations and matching LVS for submitted designs.
6. SDF gate-level simulation with at least two seeds; reduce the simulation period to find the failure boundary and compare with STA.
7. SDF-based power analysis, component/submodule breakdown, and comparison with Part 1.
8. Final area, period, power, energy per MAC, FOM, and gains relative to the baseline.

Keep `scripts/sta_metrics.tcl` unchanged. The reviewed rules permit changing only `CLK_PERIOD` in the SDC; do not introduce timing exceptions to manufacture better results. Consult the handout before changing protected testbench/reference/setup files.

Possible next optimization, after establishing the sign-off baseline: test a shorter period, such as 5.4 ns then 5.2 ns, and remeasure timing/power. The 6 ns constraint minus +1.023 ns Innovus setup slack suggests roughly 4.977 ns only under the same timing model; it is not a verified sign-off minimum period.

The handout's definitions give:

```text
E_MAC = P * T / 32
FOM = A * E_MAC * T
```

Thus FOM is proportional to A*P*T^2 with consistent units. Power changes with frequency/activity and must be remeasured; do not hold it constant to promise an optimization benefit.

Working estimate previously discussed: 8-16 hours of active Part 3 work spread over several days, plus tool-license and dashboard turnaround. This is a planning estimate, not a measured runtime. Script readiness, physical verification, SDF debug, and official timing correlation are the main unknowns.

## 11. Next actions

1. Source/evidence synchronization is complete at the recorded main commit `24b1188`. Keep this updated context in the laptop repository. Do not pull/merge GitHub's Markdown documents into PARCC.
2. Before any new development, inspect the relevant repository's current Git status rather than assuming it still matches this snapshot. Preserve the local report and context edits.
3. Make sure the report source/PDF and screenshots stored in the repository are the verified final versions; the code/evidence push alone does not establish which PDF/TeX copy is current.
4. Establish the 80%/6 ns Part 3 sign-off baseline before further optimizations.

Do not rerun completed Part 2 work just because the old laptop handoff or script still has TODOs.

