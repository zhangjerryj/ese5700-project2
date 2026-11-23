from pathlib import Path
helpers=Path('out/part1_20261123/run_remaining.py').read_text().split('prepared=[]')[0]
exec(compile(helpers.replace('root.mkdir(exist_ok=False)','root.mkdir(exist_ok=True)'), 'helpers', 'exec'))
base=src/'out/part1_20261123'
final=base/'final';final.mkdir(exist_ok=True)
print('WAITING_FOR_FINAL_CLOCK_COMPARISON',flush=True)
clockfile=base/'clock_remaining/results.json'
while True:
 try:
  clocks=json.loads(clockfile.read_text())
  tested={(x['variant'],x['period_ns']) for x in clocks['results']+clocks['failures']}
  if {('combined_trim',6.0),('combined_trim',5.5)}.issubset(tested) and 'ALL_CLOCK_BATCH_COMPLETE' in (base/'clock_all.log').read_text():break
 except (FileNotFoundError,json.JSONDecodeError):pass
 time.sleep(10)
common=json.loads((base/'new_results/results.json').read_text())
allclocks=json.loads((base/'clock_all/results.json').read_text());clocks['results']+=allclocks['results']
candidates=[r for r in common['results']+clocks['results'] if r['variant'].startswith('combined') and r['violations']==0 and r['wns_ps']>=100]
if not candidates:raise RuntimeError('No final candidate with at least 100 ps synthesis slack')
chosen=min(candidates,key=lambda r:r['fom_syn']);d=Path(chosen['directory'])
(final/'selected.json').write_text(json.dumps(chosen,indent=2))
print('SELECTED',json.dumps(chosen),flush=True)
branch=subprocess.check_output(['git','symbolic-ref','--short','HEAD'],cwd=src,universal_newlines=True).strip()
if branch!='experiment/remaining-part1-20261123':raise RuntimeError('Unexpected working branch: '+branch)
if subprocess.check_output(['git','diff','--name-only'],cwd=src,universal_newlines=True).strip():raise RuntimeError('Tracked working files changed before final adoption')
for tree in ['tb','ref']:
 for f in (src/tree).rglob('*'):
  if f.is_file() and (d/f.relative_to(src)).read_bytes()!=f.read_bytes():raise RuntimeError('Frozen source differs: '+str(f))
backup=final/'before_adoption';backup.mkdir()
files=['rtl/nvdla/NV_NVDLA_CMAC_CORE_'+n+'.v' for n in ['mac','rt_in','rt_out']]+['constraints/cmac_top.sdc','scripts/genus.tcl']
for name in files:
 dest=backup/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src/name,dest)
shutil.copytree(src/'out/reports',backup/'reports')
for name in ['cmac_top.syn.v','cmac_top.syn.sdc','lec.do']:
 if (src/'out'/name).exists():shutil.copy2(src/'out'/name,backup/name)
for name in files:shutil.copy2(d/name,src/name)
env=os.environ.copy();env.update(CG='1',RETIME='0',FLAT='0');env.pop('MAKEFLAGS',None)
for seed in range(1,6):run(src,env,['make','sim','SIM=xrun','SEED='+str(seed)],str(final/('sim_seed'+str(seed)+'.log')),True)
run(src,env,['make','vcd','SIM=xrun'],str(final/'power.log'),True)
t=run(src,env,['make','syn'],str(final/'syn.log'))
if 'PART1_SYNTHESIS_COMPLETE' not in t:raise RuntimeError('Final synthesis incomplete')
r=metrics(src,chosen['variant'],chosen['period_ns'])
(final/'metrics.json').write_text(json.dumps(r,indent=2))
if r['wns_ps']<0 or r['violations']:raise RuntimeError('Final synthesis misses timing')
t=run(src,env,['make','lec'],str(final/'lec.log'))
if not re.search(r'Hierarchical\s+Compare\s+Result\s*:\s*Equivalent',t,re.I):raise RuntimeError('LEC did not report Equivalent')
run(src,env,['make','gls0'],str(final/'gls0.log'),True)
proof={'status':'PASS','rtl_seeds':[1,2,3,4,5],'power':'PASS','lec':'Equivalent','gls0':'PASS','metrics':r}
(final/'verification.json').write_text(json.dumps(proof,indent=2))
print('FINAL_VERIFIED',json.dumps(proof),flush=True)
