#!/usr/bin/env python3
"""Each list entry of sub-task 14.8 compiled alone in a file and run on one lane against its record.

lone_replay.py [entry ...], SEED=<n> the file's seed, ASSET=<name> a chosen repeat's stream. One lane, round robin at a
10 ms slice: every wait must be answered and every task exit, the CPU equal the compile report's demand and, for an entry
that replays its recorded threads, the drawn repeat's own; the end is read beside the repeat's.
"""
import sys,json,os,pathlib,collections,heapq,tempfile,yaml
R=pathlib.Path(__file__).resolve().parents[6]; sys.path.insert(0,str(R/'dataset/tools'))
from wlc import Library, Timeline, compile_timeline
from wlc import threads as TH
from wlc.linter import lint_canonical, load_schema
S=pathlib.Path(tempfile.mkdtemp()); SLICE=10_000
if os.environ.get('ASSET'):   # a chosen repeat in place of the seed's draw
    whole=TH.unroll_batch; TH.unroll_batch=lambda *x,**k: whole(*x,**{**k,'asset_name':os.environ['ASSET']})
J={'upgrade-terminal':('package-upgrade-typed','apt',{'total_work':'24.110s'}),'upgrade-editor':('package-upgrade-typed','apt',{'total_work':'24.110s'}),
   'module-build-terminal':('module-build-orchestrator-typed','dkms',{'parallelism_cap':8,'child_name':'cc1'}),'module-build-editor':('module-build-orchestrator-typed','dkms',{'parallelism_cap':8,'child_name':'cc1'}),
   'package-lists':('package-lists-update','apt.systemd.dai',{'total_work':'8.617s'}),'backup-now':('incremental-backup-button','deja-dup',{'total_work':'whole'}),'snap-refresh':('snap-refresh','snapd',{'total_work':'whole'})}
lib=Library(R/'dataset/archetypes.yaml'); schema=load_schema(R/'dataset/schema/workload.schema.json')
def lane(ev):
    """round robin: a task runs to its voluntary block or 10 ms, then the first ready"""
    prog={}; pc=collections.Counter(); tok=collections.Counter(); wait={}; q=[]; n=0; now=0; ended=set(); spawn=[]
    def push(t,x):
        nonlocal n; n+=1; heapq.heappush(q,(t,n,x))
    sp={}
    for e in ev:
        if e['op']=='arrive':
            prog[e['id']]=e['program']; push(e['t'],e['id'])
            if e.get('spawn_table'): sp[e['id']]=[list(e['spawn_table']),e['fork_cap'],0,None]
    parent={}; cpu=collections.Counter(); left={}
    while q:
        t,_,x=heapq.heappop(q); now=max(now,t); P=prog[x]
        while True:
            if pc[x]>=len(P): ended.add(x); break
            o=P[pc[x]]; k=o['op']
            if k=='RUN':
                us=left.pop(x,o['us']); d=min(us,SLICE); now+=d; cpu[x]+=d
                if us>d:
                    left[x]=us-d
                    if q and q[0][0]<=now: push(now,x); break
                else: pc[x]+=1
            elif k=='SLEEP': pc[x]+=1; push(now+o['us'],x); break
            elif k=='WAIT_UNTIL': pc[x]+=1; push(max(now,o['t']),x); break
            elif k=='WAKE':
                c=o.get('channel') or f"job:{o['target']}"; pc[x]+=1
                if wait.get(c)==o['target']: del wait[c]; push(now,o['target'])
                else: tok[c]+=1
            elif k=='WAIT':
                c=o['channel']
                if c.startswith('children:'):
                    if sp[x][2]==0: pc[x]+=1; continue
                    sp[x][3]='all'; break
                if tok[c]: tok[c]-=1; pc[x]+=1
                else: pc[x]+=1; wait[c]=x; break
            elif k=='FORK':
                s=sp[x]
                if s[2]>=s[1]: s[3]='slot'; break
                ch=s[0].pop(0); prog[ch['id']]=ch['program']; parent[ch['id']]=x; s[2]+=1; pc[x]+=1; push(now,ch['id'])
            elif k=='EXIT':
                ended.add(x); p=parent.get(x)
                if p:
                    s=sp[p]; s[2]-=1
                    if s[3]=='slot' or (s[3]=='all' and s[2]==0): s[3]=None; push(now,p)
                break
            else: raise SystemExit(k)
    return now,cpu,ended,prog,wait
for entry,(arch,name,bind) in J.items():
    if len(sys.argv)>1 and entry not in sys.argv[1:]: continue
    arr={'id':'job','name':name,'archetype':arch,'arrive':'0s','entry':entry,'bind':bind,'source':{k:'meas-ci:background:2026-12-27' if k=='total_work' else 'convention' for k in bind}}
    tasks=[arr]; focus=[]
    if entry.endswith('-editor'):
        tasks.insert(0,{'id':'editor','name':'code','archetype':'code-editor','entry':'code','arrive':'0s','depart':'300s'})
    f=S/f'alone-{entry}.timeline.yaml'; f.write_text(yaml.safe_dump({'meta':{'id':f'alone-{entry}','seed':int(os.environ.get('SEED','1')),'duration':'300s','demand':'calibration'},'focus':[],'tasks':tasks}))
    c,rep=compile_timeline(Timeline(f,lib),lib,'single'); err=lint_canonical(c,schema)
    ev=[e for e in c['events'] if not str(e.get('id','')).startswith('editor')]
    end,cpu,ended,prog,wait=lane(ev)
    demand=sum(v for k,v in rep['per_task'].items() if not k.startswith('editor'))
    out={'lint':len(err),'label':c['ground_truth'],'tasks':len(prog),'exited':len(ended),'cpu_s':round(sum(cpu.values())/1e6,3),'demand_s':round(demand/1e6,3),'end_s':round(end/1e6,2)}
    if 'threads' in (lib.entry(arch).get('params') or {}):
        r=next(iter(rep['replay'].values())); a=r['slices'][0]['asset']; ph=TH._load(a)['phases']['job']
        out.update(asset=a,record_cpu_s=round(sum(x[2] for t in ph['threads'] for x in t['runs'])/1e6,3),record_end_s=round(max(x[1]+x[2] for t in ph['threads'] for x in t['runs'])/1e6,2),job_threads=len(ph['threads']))
    print(entry,out,err[:3]); print('   ',[ (p['pid'],p['name'],p.get('parent'),p['cmdline'][:50]) for p in c['processes'] if p['pid']>4 ][-4:])
