#!/usr/bin/env python3
"""snapd's wakes and CPU over the refresh's tasks, per repeat (sub-task 14.8).

Usage: wakes_by_task.py <pool folder>, the landed repeats of `snap-refresh` (pool_runs.py's folder).
A task spans from the end of the task before it to its own (snapd's record of the change). Per task, the six with the
most wakes: (snapd's switch-outs that were not preemptions, the runtime's monitor thread apart; that thread's; snapd's
CPU, ms; the task's span, s). The monitor thread is the process's second (tid = pid + 1), in every repeat the one that
runs about 6 us and sleeps about 70 us.
"""
import datetime
import glob
import gzip
import json
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6, "dataset", "tools"))
from meas.campaign.analyze import ROW,TASK
def ts(s):
    s=re.sub(r'(\.\d{6})\d*',r'\1',s.replace('Z','+00:00')); return datetime.datetime.fromisoformat(s).timestamp()
for d in sorted(glob.glob(os.path.join(sys.argv[1], '*', '*-full')),key=lambda x:int(re.search(r'-r(\d+)-',x).group(1))):
    ck=json.load(open(d+'/clock.json')); off=ck['real_ns']/1e9-ck['mono_ns']/1e9
    run=json.load(open(d+'/snap_refresh_run.json')); ch=run.get('change',run)
    tasks=[(t['kind'],ts(t['spawn-time']),ts(t['ready-time'])) for t in ch['tasks']]
    # a task runs from the previous one's end to its own
    tasks.sort(key=lambda t:t[2]); edges=[]; prev=ts(ch['spawn-time'])
    for k,a,b in tasks: edges.append((k,prev-off,b-off)); prev=b
    pid=None; cnt={}; cpu={}; sysn={}
    for line in gzip.open(d+'/perf.snap-refresh.timehist.txt.gz','rt'):
        m=ROW.match(line)
        if not m: continue
        t,c,task,w,dl,rn,st=m.groups(); tm=TASK.match(task.strip())
        if not tm or c not in('0003','3'): continue
        t=float(t); tid=int(tm.group(2)); p=int(tm.group(3) or tid)
        if tm.group(1)!='snapd' : continue
        for k,a,b in edges:
            if a<=t<b:
                cpu[k]=cpu.get(k,0)+float(rn)
                if tid==p+1: sysn[k]=sysn.get(k,0)+1
                elif st and st[0]!='R': cnt[k]=cnt.get(k,0)+1
                break
    top=sorted(cnt,key=lambda k:-cnt[k])[:6]
    dur={k:round(b-a,2) for k,a,b in edges}
    print(os.path.basename(d).split('-')[-2],{k:(cnt[k],sysn.get(k,0),round(cpu[k]),dur[k]) for k in top})
