from pathlib import Path
helpers=Path('out/part1_20261123/run_remaining.py').read_text().split('prepared=[]')[0]
exec(compile(helpers.replace('root.mkdir(exist_ok=False)','root.mkdir(exist_ok=True)'), 'helpers', 'exec'))
base=src/'out/part1_20261123';final=base/'final'
print('WAITING_FOR_FINAL_BUILD',flush=True)
while not (final/'verification.json').exists():time.sleep(10)
d=base/'done_check_final';d.mkdir()
for name in ['rtl','ref','tb','constraints']:shutil.copytree(src/name,d/name)
shutil.copy2(src/'Makefile',d/'Makefile')
shutil.copy2(base/'remaining/done_check_combined_all/done_check.sv',d/'done_check.sv')
f=d/'rtl/filelist.f';f.write_text(f.read_text()+'\ndone_check.sv\n')
t=run(d,os.environ.copy(),['make','sim','SIM=xrun','SEED=5'],str(final/'done_check.log'),True)
m=re.search(r'PART1_DONE_CHECK: completed, (\d+) layer-end pulses checked',t)
if not m or int(m[1])<1:raise RuntimeError('Done monitor did not check a pulse')
(final/'done_verified.json').write_text(json.dumps({'status':'PASS','layer_end_pulses':int(m[1]),'seed':5},indent=2))
print('FINAL_DONE_TIMING_PASS',m[1],flush=True)
