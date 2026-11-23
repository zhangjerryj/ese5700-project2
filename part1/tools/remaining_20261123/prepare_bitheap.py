from pathlib import Path
import os, shutil, subprocess, re, csv, json, time
src=Path.cwd().resolve()
root=src/'out'/'part1_20261123'/'remaining_v2'
root.mkdir(exist_ok=False)
rows=[]
failed=[]
mac='NV_NVDLA_CMAC_CORE_mac.v'

def run(d,env,args,log,sim=False):
    print('RUN',d.name,' '.join(args),flush=True)
    with (d/log).open('w') as f:
        p=subprocess.run(args,cwd=d,env=env,stdout=f,stderr=subprocess.STDOUT)
    t=(d/log).read_text(errors='replace')
    if p.returncode: raise RuntimeError(log+' exit '+str(p.returncode))
    if sim:
        m=re.search(r'DUT latency\s+(\d+)\.\.(\d+) cycles',t)
        if 'tb_cmac: PASS' not in t or 'tb_cmac: FAIL' in t or not m or int(m[2])>12 or 'WARNING reference RTL mismatched' in t:
            raise RuntimeError(log+' simulation failed')
    return t

def num(t,pat,default=None):
    m=re.search(pat,t,re.M)
    if m:return float(m[1])
    if default is not None:return default
    raise RuntimeError('Missing '+pat)

def metrics(d,tag,p):
    q=(d/'out/reports/syn_qor.rpt').read_text()
    pw=(d/'out/reports/syn_power.rpt').read_text()
    cg=(d/'out/reports/syn_clock_gating.rpt').read_text()
    groups=re.findall(r'^\s*(\S+)\s+([-+\d.]+)\s+([-+\d.]+)\s+(\d+)\s*$',q,re.M)
    groups=[x for x in groups if x[0]=='clk' or x[0].startswith('cg_enable')]
    if not groups:raise RuntimeError('No timing results')
    reported=num(q,r'^clk\s+([\d.]+)\s*$')/1000
    if abs(reported-p)>0.001:raise RuntimeError('Wrong clock period')
    r=dict(variant=tag,period_ns=p,wns_ps=min(float(x[1]) for x in groups),violations=sum(int(x[3]) for x in groups),area_um2=num(q,r'^Cell Area\s+([\d.]+)'),sequential_cells=int(num(q,r'^Sequential Instance Count\s+(\d+)')))
    r['icgs']=int(num(cg,r'Total Clock Gating Instances\s+(\d+)',0))
    r['flip_flops']=int(num(cg,r'Total Flip-flops\s+(\d+)',r['sequential_cells']-r['icgs']))
    r['gated_flops']=int(num(cg,r'Total Gated Flip-flops\s+(\d+)',0))
    for label,key in [('Subtotal','power_mW'),('register','register_mW'),('clock','clock_mW')]:
        r[key]=num(pw,r'^\s*'+label+r'\s+\S+\s+\S+\s+\S+\s+([\deE.+-]+)')*1000
    r['fom_syn']=r['area_um2']/0.7*r['power_mW']*p*p/32
    r['directory']=str(d)
    return r

def save():
    (root/'results.json').write_text(json.dumps(dict(results=rows,failures=failed),indent=2))
    if rows:
        with (root/'summary.csv').open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def trim(d):
    f=d/'rtl/nvdla/NV_NVDLA_CMAC_CORE_rt_in.v'
    text=f.read_text();header=text[:re.search(r'(?m)^wire ',text).start()]
    body=[]
    for kind in ['dat','wt']:
        for i in range(8):body.append('assign in_%s_data%d = sc2mac_%s_data%d;'%(kind,i,kind,i))
        for field in ['mask','pvld']+(['pd'] if kind=='dat' else ['sel']):
            body.append('assign in_%s_%s = sc2mac_%s_%s;'%(kind,field,kind,field))
    body+=['assign in_dat_stripe_st = in_dat_pd[5];','assign in_dat_stripe_end = in_dat_pd[6];','endmodule']
    f.write_text(header+'// Part 1(e): bypass both input transport stages.\n'+'\n'.join(body)+'\n')
    f=d/'rtl/nvdla/NV_NVDLA_CMAC_CORE_rt_out.v'
    text=f.read_text();header=text[:re.search(r'(?m)^wire ',text).start()]
    body=['assign mac2accu_data%d = out_data%d;'%(i,i) for i in range(4)]
    body+=['assign mac2accu_%s = out_%s;'%(x,x) for x in ['mask','pd','pvld']]
    body+=['// Remove two transport cycles from done as well; retain its relative timing.',
           'reg done_q;', 'always @(posedge nvdla_core_clk or negedge nvdla_core_rstn)',
           '  if (!nvdla_core_rstn) done_q <= 1\'b0;',
           '  else done_q <= out_pd[8] & out_pd[6] & out_pvld;',
           'assign dp2reg_done = done_q;','endmodule']
    f.write_text(header+'// Part 1(e): bypass both output transport stages.\n'+'\n'.join(body)+'\n')


def dotprod(d,pipeline=False,isolation=False):
    f=d/'rtl/nvdla'/mac;text=f.read_text();header=text[:text.index('////////////////// unpack')]
    lines=['// Shared signed bit-heap dot product; Booth-free exact int8 arithmetic.',
           '// Baugh-Wooley sign correction is pooled across all eight lanes.',
           'wire [7:0] lane_en = dat_actv_pvld & wt_actv_pvld & dat_actv_nz & wt_actv_nz;']
    cols=[[] for _ in range(19)]
    for lane in range(8):
        amask=' & {8{lane_en[%d]}}'%lane if isolation else ''
        lines.append('wire [7:0] a%d = dat_actv_data[%d +: 8]%s;'%(lane,lane*8,amask))
        lines.append('wire [7:0] b%d = wt_actv_data[%d +: 8] & {8{lane_en[%d]}};'%(lane,lane*8,lane))
        for i in range(8):
            for j in range(8):
                term='(a%d[%d] & b%d[%d])'%(lane,i,lane,j)
                if (i==7)!=(j==7):term='~'+term
                name='pp_%d_%d_%d'%(lane,i,j)
                lines.append('wire %s = %s;'%(name,term));cols[i+j].append(name)
    correction=(8*(256-32768))&0x7ffff
    for bit in range(19):
        if (correction>>bit)&1:cols[bit].append("1'b1")
    stage=0
    while max(map(len,cols))>2:
        nxt=[[] for _ in range(19)]
        for bit,terms in enumerate(cols):
            n=len(terms)//3
            for group in range(n):
                a,b,c=terms[group*3:group*3+3]
                s='s_%d_%d_%d'%(stage,bit,group);carry='c_%d_%d_%d'%(stage,bit,group)
                lines.append('wire %s, %s;'%(s,carry))
                lines.append("assign {%s, %s} = {1'b0,%s} + {1'b0,%s} + {1'b0,%s};"%(carry,s,a,b,c))
                nxt[bit].append(s)
                if bit<18:nxt[bit+1].append(carry)
            nxt[bit]+=terms[3*n:]
        cols=nxt;stage+=1
    for row in range(2):
        bits=[terms[row] if len(terms)>row else "1'b0" for terms in cols]
        lines.append('wire [18:0] reduced_%d = {%s};'%(row,','.join(reversed(bits))))
    lines+=['wire beat = dat_actv_pvld[0] & wt_actv_pvld[0];','reg [2:0] valid_q;',
            'reg [18:0] sum_q1, sum_q2, sum_q3;']
    if pipeline:lines+=['reg [18:0] carry_q1;']
    lines+=['always @(posedge nvdla_core_clk) begin','  valid_q <= {valid_q[1:0], beat};']
    if pipeline:lines+=['  if (beat) begin sum_q1 <= reduced_0; carry_q1 <= reduced_1; end',
                        '  if (valid_q[0]) sum_q2 <= sum_q1 + carry_q1;']
    else:lines+=['  if (beat) sum_q1 <= reduced_0 + reduced_1;','  if (valid_q[0]) sum_q2 <= sum_q1;']
    lines+=['  if (valid_q[1]) sum_q3 <= sum_q2;','end','assign mac_out_data = sum_q3;',
            'assign mac_out_pvld = valid_q[2];','endmodule']
    f.write_text(header+'\n'.join(lines)+'\n')
for tag in ['dotprod','combined_all']:
    d=root/(tag+'_P5.2');d.mkdir()
    for name in ['rtl','ref','tb','scripts','constraints','tools']:
        if (src/name).exists():shutil.copytree(src/name,d/name)
    shutil.copy2(src/'Makefile',d/'Makefile')
    dotprod(d,tag=='combined_all',tag=='combined_all')
    if tag=='combined_all':trim(d)
    sdc=d/'constraints/cmac_top.sdc';sdc.write_text(re.sub(r'(?m)^set CLK_PERIOD\s+[\d.]+','set CLK_PERIOD 5.2',sdc.read_text()))
    gs=d/'scripts/genus.tcl';text=gs.read_text()
    text=text.replace('write_hdl >','report_timing -from [get_ports {dat_* wt_*}] -max_paths 10 > $R/syn_io_inputs.rpt\nreport_timing -to [all_outputs] -max_paths 10 > $R/syn_io_outputs.rpt\nwrite_hdl >')
    gs.write_text(re.sub(r'(?m)^exit\s*$','puts "PART1_SYNTHESIS_COMPLETE"\nexit',text))
    env=os.environ.copy();env.update(CG='1' if tag=='combined_all' else '0',RETIME='0',FLAT='0');env.pop('MAKEFLAGS',None)
    for seed in range(1,6):run(d,env,['make','sim','SIM=xrun','SEED='+str(seed)],'sim_seed'+str(seed)+'.log',True)
    run(d,env,['make','vcd','SIM=xrun'],'power.log',True)
    print('BITHEAP_SIM_PASS',tag,flush=True)
print('BITHEAP_PREPARATION_COMPLETE',flush=True)
