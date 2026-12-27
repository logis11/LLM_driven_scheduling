#!/usr/bin/env python3
"""The kernel's effect and the start's on the upgrade's CPU (sub-task 14.8, method §8).

Usage, from the repository's root: upgrade.py <pool of the unattended upgrade on today's runner> <pool of the typed upgrade>,
the two folders pool_runs.py keeps. Prints each pool's CPU total with its 95 % half-width, the differences with Welch's
95 % interval, and the user CPU by program, per job, from the taskstats rows of every landed repeat.
"""
import json,os,statistics as st,sys
sys.path.insert(0,'dataset/tools')
from meas.stability import t975
R='_dev/research/jioh/'
S=[('timer 6.17',R+'task-9.10-scenarios-timelines/campaign/upgrade/results/pooled.json','upgrade','upgrade-install'),
   ('timer 7.0',sys.argv[1]+'/pooled.json','upgrade','upgrade-install'),
   ('typed 7.0',sys.argv[2]+'/pooled.json','typed-upgrade','typed-upgrade')]
V={}
for n,f,a,ph in S:
    e=json.load(open(f))['runs'][a]; p=e['phases'][ph]; c=[x/1e6 for x in p['program_cpu_us'].values()]
    V[n]=c; k=len(c); m=st.fmean(c); h=t975(k)*st.stdev(c)/k**.5
    def r(t):
        t=p['all'][t]; N=sum(t['repeat_n'].values()); return round(sum((x or 0)*t['repeat_n'][i] for i,x in t['repeat_mean'].items())/N,2),round(N/k)
    print(n,'k',k,'cpu',round(m,3),'±',round(h,3),'range',round(min(c),2),round(max(c),2),'run mean,n',r('batch_run_us'),'block',r('batch_block_us'),set(e['kernel'].values()),'procs',{len(x) if x else 0 for x in p['processes'].values()})
def d(a,b):
    x,y=V[a],V[b]; vx,vy=st.variance(x)/len(x),st.variance(y)/len(y); df=(vx+vy)**2/(vx**2/(len(x)-1)+vy**2/(len(y)-1)); q=t975(int(df)+1)*(vx+vy)**.5; m=st.fmean(y)-st.fmean(x); B=st.fmean(x)
    print(f'{b} less {a}: {m:.3f} s ({100*m/B:.1f} %), 95 % interval {100*(m-q)/B:.1f} to {100*(m+q)/B:.1f} %')
d('timer 6.17','timer 7.0'); d('timer 7.0','typed 7.0'); d('timer 6.17','typed 7.0')
import json,os,glob,collections,sys
sys.path.insert(0,'_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/scripts/desktop-record')
import importlib.util
sp=importlib.util.spec_from_file_location('mp','_dev/research/jioh/task-14.5-to-14.8-the-datasets-material/scripts/desktop-record/meas-procs.py'); mp=importlib.util.module_from_spec(sp); sp.loader.exec_module(mp)
def run(g,ph,roots):
    T=collections.Counter(); N=collections.Counter(); k=0
    for d in glob.glob(g):
        k+=1; procs=mp.processes(mp.read(f'{d}/taskstats.{ph}.tsv')); kids=collections.defaultdict(list)
        for p in procs.values(): kids[p['ppid']].append(p['tgid'])
        cols=list(next(iter(procs.values()))['threads'][0])
        ck=[c for c in cols if 'run' in c or 'cpu' in c or 'utime' in c or 'stime' in c]
        def w(t):
            p=procs[t]; T[p['name']]+=sum(float(x[C]) for x in p['threads']); N[p['name']]+=1
            for c in kids[t]: w(c)
        C='cpu_run_real_total' if 'cpu_run_real_total' in cols else ck[0]
        for p in procs.values():
            if p['name'] in roots and procs.get(p['ppid'],{'name':None})['name'] not in roots: w(p['tgid'])
    return {n:(v/k,N[n]/k) for n,v in T.items()},ck
a,ck=run(sys.argv[1]+'/*/*-full','upgrade-install',('apt.systemd.dai',)); b,_=run(sys.argv[2]+'/*/*-full','typed-upgrade',('apt',))
print('user CPU by program, us a job, and its processes; totals',sum(v[0] for v in a.values()),sum(v[0] for v in b.values()))
for n in sorted(set(a)|set(b),key=lambda n:-abs(a.get(n,(0,0))[0]-b.get(n,(0,0))[0]))[:12]: print(f'{n:18} timer {a.get(n,(0,0))}  typed {b.get(n,(0,0))}')
