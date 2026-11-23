from pathlib import Path
import json,shutil,re,time,csv
src=Path.cwd();base=src/'out/part1_20261123'
print('WAITING_FOR_CLOCKS_AND_FINAL_PROOF',flush=True)
while 'REMAINING_CLOCK_BATCH_COMPLETE' not in (base/'clock_new.log').read_text() or not (base/'final/verification.json').exists():time.sleep(10)
common=json.loads((base/'new_results/results.json').read_text());clocks=json.loads((base/'clock_remaining/results.json').read_text());proof=json.loads((base/'final/verification.json').read_text())
allclocks=json.loads((base/'clock_all/results.json').read_text());clocks['results']+=allclocks['results'];clocks['failures']+=allclocks['failures']
rows=common['results']+clocks['results'];final=proof['metrics']
archive=src/'part1/reports/remaining_20261123';archive.mkdir(parents=True,exist_ok=False)
reports=['syn_qor.rpt','syn_area.rpt','syn_power.rpt','syn_power_hier.rpt','syn_clock_gating.rpt','syn_flops.rpt','syn_timing.rpt','syn_timing_top20.rpt','syn_io_inputs.rpt','syn_io_outputs.rpt','syn_check.rpt']
def bundle(d,dest,logs):
 dest.mkdir(parents=True,exist_ok=True)
 for name in reports:
  f=d/'out/reports'/name
  if f.exists():shutil.copy2(f,dest/name)
 for f in logs:
  if f.exists():shutil.copy2(f,dest/(f.stem+'.txt'))
for r in rows:
 d=Path(r['directory']);dest=archive/(r['variant']+'_P'+str(r['period_ns']))
 bundle(d,dest,[d/('sim_seed'+str(s)+'.log') for s in range(1,6)]+[d/'power.log',d/'gls0.log'])
bundle(src,archive/'final',list((base/'final').glob('*.log')))
for name in ['selected.json','metrics.json','verification.json']:shutil.copy2(base/'final'/name,archive/'final'/name)
(archive/'results.json').write_text(json.dumps({'common':common,'clocks':clocks,'final':proof},indent=2))
with (archive/'summary.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
reproduce=src/'part1/tools/remaining_20261123';reproduce.mkdir(parents=True,exist_ok=True)
for name in ['run_remaining.py','prepare_bitheap.py','measure_new.py','clock_new.py','clock_all.py','finalize_new.py','archive_new.py']:shutil.copy2(base/name,reproduce/name)
finalrtl=src/'part1/rtl/final_remaining';finalrtl.mkdir(parents=True,exist_ok=True)
for name in ['mac','rt_in','rt_out']:shutil.copy2(src/'rtl/nvdla'/('NV_NVDLA_CMAC_CORE_'+name+'.v'),finalrtl/('NV_NVDLA_CMAC_CORE_'+name+'.v'))
shutil.copy2(src/'constraints/cmac_top.sdc',finalrtl/'cmac_top.sdc')
lines=['# Remaining Part 1 optimizations and verification','', 'Implemented and measured on November 23, 2026. Earlier pipeline, isolation and gating experiments were retained. New measurements below use Genus 23.10 and Xcelium 24.03, the unchanged reference/testbench, one clock, the existing I/O constraints, and per-period RTL power VCDs.','', '## Arithmetic restructuring (1.4b)','', 'The new eight-lane signed INT8 dot product builds a shared Baugh-Wooley bit heap. It complements the sign-crossing partial products, pools the eight correction constants into 0x40800 modulo 2^19, compresses columns to two rows using 3:2 compressors, then uses one final 19-bit carry-propagate adder. Lane masks are applied before partial-product generation. The standalone variant preserves the three MAC register stages and nine-cycle external latency. The combined arithmetic variant registers the carry-save rows before the final adder and uses isolation, enables and wrapper trimming. All five seeds and the power workload passed for both variants.','', 'This experiment is retained as a measured ablation even when it loses to the existing pipelined MAC. A shared partial-product tree does not guarantee a smaller mapped circuit: the explicit radix-2 heap and its enable fan-out can cost more than the synthesis tool multiplier architecture.','', '## Wrapper trimming (1.4e)','', 'Both input transport stages and both output transport stages were bypassed. The done chain was shortened by two stages, preserving its original two-cycle lead relative to the layer-end output. A separate simulation monitor checked this relation. The external latency falls from nine to five cycles and the design removes 500 flip-flops: 318 input and 182 output/control flops. Interface ports, throughput, active-state logic and top-level valid/metadata alignment are preserved.','', '## Measurements','', 'FF counts exclude ICG cells. FOM_syn = (area / 0.7) * power_mW * period_ns^2 / 32; lower is better. These are synthesis estimates, not routed sign-off results.','', '| Variant | Period ns | Area um2 | FF | ICG | WNS ps | Power mW | FOM_syn |','|---|---:|---:|---:|---:|---:|---:|---:|']
for r in rows:lines.append('| {variant} | {period_ns:g} | {area_um2:.3f} | {flip_flops} | {icgs} | {wns_ps:.1f} | {power_mW:.5f} | {fom_syn:.1f} |'.format(**r))
lines+=['','Previously saved 5.2 ns comparisons: baseline area 61982.370 um2, 1600 FF, power 5.938 mW; prior combined area 32863.806 um2, 2108 FF, power 2.89868 mW. Adding trimming to that combined design at 5.2 ns reduces area 9.63%, power 10.74%, and FOM 19.33%.','', 'Shortest passing periods below are the shortest tested points in these new runs, not proof of an absolute minimum:']
for tag in sorted(set(r['variant'] for r in rows)):
 good=[r['period_ns'] for r in rows if r['variant']==tag and r['wns_ps']>=0 and r['violations']==0]
 bad=[r['period_ns'] for r in rows if r['variant']==tag and (r['wns_ps']<0 or r['violations'])]
 lines.append('- '+tag+': shortest passing '+(str(min(good))+' ns' if good else 'none')+'; failing tested periods '+str(bad)+'.')
lines+=['','## Selected final design','', 'Selected {variant} at {period_ns:g} ns: area {area_um2:.3f} um2, {flip_flops} FF, {icgs} ICGs, WNS {wns_ps:.1f} ps, power {power_mW:.5f} mW, FOM_syn {fom_syn:.1f}.'.format(**final),'', 'Selection minimizes FOM among the tested combined candidates with at least 100 ps synthesis slack. Root RTL and CLK_PERIOD were updated to this candidate; its VCD, netlist and reports were rebuilt together. Original root sources and reports are backed up under out/part1_20261123/final/before_adoption.','', '## Verification (1.5)','', 'Final root build: seeds 1-5 PASS; power workload PASS; Conformal hierarchical comparison Equivalent; zero-delay gate-level simulation PASS. Exact logs and final metrics are in part1/reports/remaining_20261123/final. The reference RTL and testbench were unchanged.','', 'Reproduce from the repository root with make sim SIM=xrun SEED=N (N=1..5), make vcd SIM=xrun, CG=1 RETIME=0 FLAT=0 make syn, make lec, and make gls0. The selected period is in constraints/cmac_top.sdc. Each source snapshot contains the three changed MAC/wrapper modules. Full experiment work directories remain under out/part1_20261123; experiment scripts are archived under part1/tools/remaining_20261123.','', 'AI assistance: ChatGPT generated the new RTL/experiment scripts and this summary; measured results and PASS/Equivalent claims come from the saved Cadence logs.','']
for name in ['syn_io_inputs.rpt','syn_io_outputs.rpt']:
 t=(src/'out/reports'/name).read_text();m=re.search(r'Path 1: ([^\n]+)',t)
 if m:lines.append('Final '+name+': '+m[1])
(src/'part1/remaining_optimizations.md').write_text('\n'.join(lines)+'\n')
print('ARCHIVE_COMPLETE',archive,flush=True)
