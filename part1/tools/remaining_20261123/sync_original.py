from pathlib import Path
import hashlib
helpers=Path('out/part1_20261123/run_remaining.py').read_text().split('prepared=[]')[0]
exec(compile(helpers.replace('root.mkdir(exist_ok=False)','root.mkdir(exist_ok=True)'), 'helpers', 'exec'))
base=src/'out/part1_20261123';final=base/'final';dst=(src/'../project2').resolve()
if dst!=Path('/vast/projects/radway/ese-5700-fall/djindal/project2'):raise RuntimeError('Unexpected original project path')
for p in [dst/'AGENTS.md',dst/'rtl/AGENTS.md',dst/'rtl/nvdla/AGENTS.md',dst/'scripts/AGENTS.md',dst/'part1/AGENTS.md']:
 if p.exists():raise RuntimeError('Review project instructions before synchronization: '+str(p))
print('WAITING_FOR_VERIFIED_FINAL_ARTIFACTS',flush=True)
while not (final/'verification.json').exists() or not (final/'done_verified.json').exists() or 'ARCHIVE_COMPLETE' not in (base/'archive_new.log').read_text():time.sleep(10)
proof=json.loads((final/'verification.json').read_text());r=proof['metrics']
for tree in ['ref','tb']:
 for f in (src/tree).rglob('*'):
  if f.is_file() and (dst/f.relative_to(src)).read_bytes()!=f.read_bytes():raise RuntimeError('Original frozen file differs: '+str(f))
for name in ['Makefile','scripts/setup.tcl']:
 if (src/name).read_bytes()!=(dst/name).read_bytes():raise RuntimeError('Original flow setup differs: '+name)
backup=dst/'out/part1_before_sync_20261123';backup.mkdir(parents=True,exist_ok=True)
(backup/'git_status.txt').write_text(subprocess.check_output(['git','status','--short'],cwd=dst,universal_newlines=True))
(backup/'tracked_changes.patch').write_bytes(subprocess.check_output(['git','diff'],cwd=dst))
archive=src/'part1/reports/remaining_20261123'
for name in ['done_check.log','done_verified.json']:
 f=final/name;shutil.copy2(f,archive/'final'/(f.stem+'.txt' if f.suffix=='.log' else f.name))
for name in ['finish_clock.py','done_final.py','sync_original.py']:shutil.copy2(base/name,src/'part1/tools/remaining_20261123'/name)
summary=src/'part1/remaining_optimizations.md';text=summary.read_text();text=text.replace('This experiment is retained as a measured ablation even when it loses to the existing pipelined MAC.', 'The standalone tree is larger and higher power than the baseline at 5.2 ns. Registering its carry-save rows and combining it with isolation, gating and wrapper trimming produces the best measured combined design.');summary.write_text(text)
def install_file(rel):
 a=src/rel;b=dst/rel
 if b.exists():
  saved=backup/rel;saved.parent.mkdir(parents=True,exist_ok=True)
  if not saved.exists():shutil.copy2(b,saved)
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,b)
def install_tree(rel):
 a=src/rel;b=dst/rel
 if not a.exists():return
 if b.exists():
  saved=backup/rel;saved.parent.mkdir(parents=True,exist_ok=True)
  if b.resolve()!=b:raise RuntimeError('Refusing to move a linked target: '+str(b))
  shutil.move(str(b),str(saved))
 b.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(a,b,symlinks=True)
for f in (src/'rtl').rglob('*'):
 if f.is_file():install_file(str(f.relative_to(src)))
for name in ['constraints/cmac_top.sdc','scripts/genus.tcl','out/cmac_top.syn.v','out/cmac_top.syn.sdc','out/cmac_rtl.vcd','out/lec.do']:install_file(name)
for name in ['fv','rtl_fv_map_db']+[p.name for p in src.glob('fv_map_*') if p.is_dir()]:install_tree(name)
for tree in ['fv','rtl_fv_map_db']+[p.name for p in src.glob('fv_map_*') if p.is_dir()]:
 if (dst/tree).exists():
  for f in (dst/tree).rglob('*'):
   if f.is_file() and f.suffix in ['.do','.tcl','.f','.v']:
    t=f.read_text(errors='replace');f.write_text(t.replace(str(src),str(dst)))
f=dst/'out/lec.do';f.write_text(f.read_text().replace(str(src),str(dst)))
if (dst/'out/reports').exists():shutil.move(str(dst/'out/reports'),str(backup/'out/reports'))
(dst/'out/reports').mkdir(parents=True)
for f in (archive/'final').glob('*.rpt'):shutil.copy2(f,dst/'out/reports'/f.name)
for name in ['part1/reports/remaining_20261123','part1/tools/remaining_20261123']+['part1/rtl/'+n for n in ['dotprod','trim','combined_trim','combined_all','final_remaining']]:install_tree(name)
install_file('part1/remaining_optimizations.md')
check=dst/'part1/reports/remaining_20261123/original_folder';check.mkdir()
manifest={}
for f in list((src/'rtl').rglob('*'))+[src/'constraints/cmac_top.sdc',src/'scripts/genus.tcl',src/'out/cmac_top.syn.v',src/'out/cmac_top.syn.sdc',src/'out/cmac_rtl.vcd']:
 if f.is_file():
  rel=str(f.relative_to(src));a=hashlib.sha256(f.read_bytes()).hexdigest();b=hashlib.sha256((dst/rel).read_bytes()).hexdigest()
  if a!=b:raise RuntimeError('Copied artifact mismatch: '+rel)
  manifest[rel]=a
(check/'source_manifest.json').write_text(json.dumps(manifest,indent=2))
print('ORIGINAL_ARTIFACTS_MATCH',len(manifest),flush=True)
env=os.environ.copy();env.update(CG='1',RETIME='0',FLAT='0');env.pop('MAKEFLAGS',None)
run(dst,env,['make','sim','SIM=xrun','SEED=1'],str(check/'sim_seed1.txt'),True)
run(dst,env,['make','gls0'],str(check/'gls0.txt'),True)
t=run(dst,env,['make','lec'],str(check/'lec.txt'))
if not re.search(r'Hierarchical\s+Compare\s+Result\s*:\s*Equivalent',t,re.I):raise RuntimeError('Original-folder LEC did not report Equivalent')
(check/'verification.json').write_text(json.dumps({'status':'PASS','rtl_seed1':'PASS','gls0':'PASS','lec':'Equivalent','artifacts_match':True,'metrics':r},indent=2))
note=['# Part 2 starting point','', 'Use this original project2 directory for Part 2. The final Part 1 design, constraints, generated netlist, power VCD and evidence have been synchronized here from project2-addendum.','', 'Final architecture: shared signed dot-product bit heap, carry-save pipeline, operand isolation, clock gating, and trimmed input/output transport stages. External latency is five cycles and throughput remains one beat per cycle.','', 'CLK_PERIOD = {period_ns:g} ns; synthesis WNS = {wns_ps:.1f} ps; area = {area_um2:.3f} um2; power = {power_mW:.5f} mW; FOM_syn = {fom_syn:.1f}; FF = {flip_flops}; ICG = {icgs}.'.format(**r),'', 'Part 2 inputs are rtl/filelist.f and its RTL, constraints/cmac_top.sdc, out/cmac_top.syn.v, and out/cmac_top.syn.sdc. out/cmac_rtl.vcd is the matching 6 ns power workload. The existing Part 2 implementation scripts were preserved.','', 'Final Part 1 checks passed: RTL seeds 1-5, power workload, Conformal equivalence, zero-delay gate simulation, and done/output timing. After copying, this original directory separately passed RTL seed 1, zero-delay gate simulation, and Conformal equivalence. SHA-256 checks confirm its RTL, timing configuration, netlist and VCD match the verified final build.','', 'If RTL changes, regenerate the VCD and synthesis outputs together with make vcd SIM=xrun and CG=1 RETIME=0 FLAT=0 make syn, then run make lec and make gls0 before continuing implementation. Preserve CG=1 when rebuilding this design.','', 'Detailed results: part1/remaining_optimizations.md. Evidence: part1/reports/remaining_20261123/. Original-folder checks and hashes: part1/reports/remaining_20261123/original_folder/. Old files replaced during synchronization were preserved in out/part1_before_sync_20261123/. Raw experiment work directories remain in ../project2-addendum/out/part1_20261123/.','', 'These are synthesis results. Part 2 placement, routing, extracted timing/power and physical verification remain to be completed.','']
(dst/'PART2_START_HERE.md').write_text('\n'.join(note))
f=dst/'README.md'
if f.exists():
 shutil.copy2(f,backup/'README.md');t=f.read_text()
 if 'PART2_START_HERE.md' not in t:f.write_text('Current verified Part 1 design and Part 2 inputs: see [PART2_START_HERE.md](PART2_START_HERE.md).\n\n'+t)
print('ORIGINAL_SYNC_VERIFIED',dst,flush=True)
