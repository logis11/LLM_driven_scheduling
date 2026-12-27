#!/usr/bin/env python3
"""The kernel's effect and the start's on the backup's CPU (sub-task 14.8, method §8).

Usage, from the repository's root: backup.py <pool of the automatic backup on today's runner> <pool of "Back Up Now">, the
two folders pool_runs.py keeps. Prints each pool's CPU total with its 95 % half-width, its runs between voluntary blocks,
the largest threads' CPU and runs, and the differences with Welch's 95 % interval.
"""
import json,sys,statistics as st
sys.path.insert(0,'dataset/tools')
from meas.stability import t975
R='_dev/research/jioh/task-9.10-scenarios-timelines/campaign/dejadup/results/pooled.json'
S=[('automatic, kernel 6.17',R,'dejadup','dejadup-incremental'),('automatic, kernel 7.0',sys.argv[1]+'/pooled.json','dejadup','dejadup-incremental'),('the button, kernel 7.0',sys.argv[2]+'/pooled.json','backup-now','backup-now')]
V={}
for n,f,a,ph in S:
    e=json.load(open(f))['runs'][a]; p=e['phases'][ph]; c=[x/1e6 for x in p['program_cpu_us'].values()]; V[n]=c; k=len(c); m=st.fmean(c)
    print(f"{n}: {k} repeats, CPU {m:.2f} s +-{100*t975(k)*st.stdev(c)/k**.5/m:.2f} %, {min(c):.1f}-{max(c):.1f}; {set(e['kernel'].values())}")
    r=p['all']['batch_run_us']; print('   runs between voluntary blocks a job',sorted(r['repeat_n'].values()))
    for t in ('deja-dup#1','duplicity#1','duplicity#2','duplicity#3','gpg#1'):
        T=p['threads'].get(t)
        if T: print('  ',t,'CPU s',round(st.fmean((v or 0) for v in T['cpu_us'].values())/1e6,1),'runs',round(st.median(T['batch_run_us']['repeat_n'].values())),sorted(T['batch_run_us']['repeat_n'].values())[:3],'...',max(T['batch_run_us']['repeat_n'].values()))
def d(a,b):
    x,y=V[a],V[b]; vx,vy=st.variance(x)/len(x),st.variance(y)/len(y); df=(vx+vy)**2/(vx**2/(len(x)-1)+vy**2/(len(y)-1)); q=t975(int(df)+1)*(vx+vy)**.5; B=st.fmean(x); m=st.fmean(y)-B
    print(f'{b} less {a}: {m:+.1f} s, {100*m/B:+.1f} % (95 % interval {100*(m-q)/B:+.1f} to {100*(m+q)/B:+.1f} %)')
d(S[0][0],S[1][0]); d(S[1][0],S[2][0]); d(S[0][0],S[2][0])
