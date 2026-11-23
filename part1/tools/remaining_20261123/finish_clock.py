from pathlib import Path
helpers=Path('out/part1_20261123/run_remaining.py').read_text().split('prepared=[]')[0]
exec(compile(helpers.replace('root.mkdir(exist_ok=False)','root.mkdir(exist_ok=True)'), 'helpers', 'exec'))
root=src/'out/part1_20261123/clock_remaining'
old=json.loads((root/'results.json').read_text());rows=old['results'];failed=old['failures']
d=root/'trim_P4.9';log=d/'syn.log'
print('FINISH_CURRENT_TRIM_RUN',flush=True)
while True:
 t=log.read_text(errors='replace')
 if 'PART1_SYNTHESIS_COMPLETE' in t and 'Normal exit.' in t:break
 try:os.kill(1777771,0)
 except ProcessLookupError:raise RuntimeError('Trim synthesis ended before its completion marker')
 time.sleep(10)
env=os.environ.copy();env.update(CG='0',RETIME='0',FLAT='0');env.pop('MAKEFLAGS',None)
r=metrics(d,'trim',4.9)
run(d,env,['make','gls0'],'gls0.log',True)
rows.append(r);save();print('CLOCK_RESULT',json.dumps(r),flush=True)
print('REMAINING_CLOCK_BATCH_COMPLETE',flush=True)
