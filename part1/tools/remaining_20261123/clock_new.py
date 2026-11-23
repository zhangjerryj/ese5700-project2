from pathlib import Path
helpers=Path('out/part1_20261123/run_remaining.py').read_text().split('prepared=[]')[0]
exec(compile(helpers.replace('root.mkdir(exist_ok=False)','root.mkdir(exist_ok=True)'), 'helpers', 'exec'))
root=src/'out/part1_20261123/clock_remaining'
root.mkdir(exist_ok=False)
mainlog=src/'out/part1_20261123/new_measurements.log'
print('WAITING_FOR_COMMON_PERIOD_BATCH',flush=True)
while 'NEW_COMMON_PERIOD_COMPLETE' not in mainlog.read_text():
 try: os.kill(1763142,0)
 except ProcessLookupError: raise RuntimeError('Common-period batch stopped before completion')
 time.sleep(10)
print('START_NEW_VARIANT_CLOCK_MEASUREMENTS',flush=True)
def measure(tag,p):
 folder='remaining_v2' if tag in ['dotprod','combined_all'] else 'remaining'
 source=src/'out/part1_20261123'/folder/(tag+'_P5.2')
 d=root/(tag+'_P'+str(p));d.mkdir()
 for name in ['rtl','ref','tb','scripts','constraints','tools']:
  if (source/name).exists():shutil.copytree(source/name,d/name)
 shutil.copy2(source/'Makefile',d/'Makefile')
 sdc=d/'constraints/cmac_top.sdc'
 sdc.write_text(re.sub(r'(?m)^set CLK_PERIOD\s+[\d.]+','set CLK_PERIOD '+str(p),sdc.read_text()))
 env=os.environ.copy();env.update(CG='1' if tag.startswith('combined') else '0',RETIME='0',FLAT='0');env.pop('MAKEFLAGS',None)
 try:
  run(d,env,['make','sim','SIM=xrun','SEED=1'],'sim_seed1.log',True)
  run(d,env,['make','vcd','SIM=xrun'],'power.log',True)
  t=run(d,env,['make','syn'],'syn.log')
  if 'PART1_SYNTHESIS_COMPLETE' not in t:raise RuntimeError('Incomplete synthesis')
  r=metrics(d,tag,p)
  run(d,env,['make','gls0'],'gls0.log',True)
  rows.append(r);save();print('CLOCK_RESULT',json.dumps(r),flush=True)
  return r
 except Exception as e:
  failed.append(dict(variant=tag,period_ns=p,error=str(e)));save();print('CLOCK_FAILED',tag,p,str(e),flush=True)
  return None
for p in [6.0,5.5]:measure('combined_trim',p)
for p in [4.9,4.8]:measure('trim',p)
r=measure('dotprod',5.6)
if r is None or r['violations'] or r['wns_ps']<0:measure('dotprod',6.0)
measure('combined_trim',3.2)
print('REMAINING_CLOCK_BATCH_COMPLETE',flush=True)
