from pathlib import Path
helpers=Path('out/part1_20261123/run_remaining.py').read_text().split('prepared=[]')[0]
exec(compile(helpers.replace('root.mkdir(exist_ok=False)','root.mkdir(exist_ok=True)'),'helpers','exec'))
root=src/'out/part1_20261123/new_results';root.mkdir(exist_ok=False)
for tag,folder in [('combined_trim','remaining'),('trim','remaining'),('dotprod','remaining_v2'),('combined_all','remaining_v2')]:
 d=src/'out/part1_20261123'/folder/(tag+'_P5.2')
 env=os.environ.copy();env.update(CG='1' if tag.startswith('combined') else '0',RETIME='0',FLAT='0');env.pop('MAKEFLAGS',None)
 try:
  for name in ['sim_seed'+str(s)+'.log' for s in range(1,6)]+['power.log']:
   if 'tb_cmac: PASS' not in (d/name).read_text():raise RuntimeError('Missing passing '+name)
  t=run(d,env,['make','syn'],'syn.log')
  if 'PART1_SYNTHESIS_COMPLETE' not in t or not (d/'out/cmac_top.syn.v').exists():raise RuntimeError('Synthesis incomplete')
  r=metrics(d,tag,5.2)
  run(d,env,['make','gls0'],'gls0.log',True)
  rows.append(r);print('RESULT',json.dumps(r),flush=True)
 except Exception as e:
  failed.append(dict(variant=tag,error=str(e)));print('FAILED',tag,str(e),flush=True)
 save()
print('NEW_COMMON_PERIOD_COMPLETE',flush=True)
