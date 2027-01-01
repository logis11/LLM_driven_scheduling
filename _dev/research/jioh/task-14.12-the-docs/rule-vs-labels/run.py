"""Run the daemon's command line under the three conditions and read each job's side from the schedule."""
import sys, os, json, subprocess, collections
from ids import *
S='/private/tmp/claude-501/s/897017563696/scratchpad/rule-vs-labels'
EX=R+'/dataset/build/shapes-single'
CONDS={'focus_rule':['--front','-10'],'catalogue':['--catalogue',R+'/daemon/catalogue/ananicy-rules'],
       'combined_rule':['--front','-10','--raised','-5','--lowered','10']}
def rank(v): return (1,0) if v[1]=='idle' else (0,v[0])
def side(v,d): return 'lowered' if rank(v)>rank(d) else 'raised' if rank(v)<rank(d) else 'same'
def run(path,fid):
    doc=json.load(open(path)); dur=doc['meta']['duration_us']
    P={p['pid']:p for p in doc['processes']}; kids=collections.defaultdict(list)
    for p in P.values(): kids[p['ppid']].append(p['pid'])
    def below(x): return [x]+[z for y in kids[x] for z in below(y)]
    def default(x):
        n=q=None
        while x is not None:
            n=P[x].get('nice') if n is None else n; q=P[x].get('policy') if q is None else q; x=P[x]['ppid']
        return (n or 0, q or 'normal')
    def own(x):
        while x is not None:
            if 'nice' in P[x] or 'policy' in P[x]: return True
            x=P[x]['ppid']
        return False
    threads=collections.Counter(e['process'] for e in doc['events'] if e['op']=='arrive')
    front=IDX[fid]['front']
    fp=collections.Counter()
    for w in doc['focus']: fp[w['pid']]+=w['t_end']-w['t_start']
    res={'id':fid,'focus':[(w['t_start'],w['t_end'],w['pid'],P[w['pid']]['name']) for w in doc['focus']],'front':front and front['application'],'cond':{}}
    gt=doc['ground_truth']; jobpids={g['pid'] for g in gt}
    works={g['entry']:(g['label'],below(g['pid'])) for g in gt}
    if front: 
        f=fp.most_common(1)[0][0]; res['front_pid']=f
        jb={x for g in gt for x in below(g['pid'])}
        works['FRONT']=('front',[x for x in below(f) if x not in jb and threads[x]])
    for c,opt in CONDS.items():
        o=f'{S}/out/{fid}.{c}'
        r=subprocess.run([sys.executable,'-B',R+'/daemon/daemon.py','--workload',path,'--condition',c,*opt,'--out-schedule',o+'.schedule.json','--out-record',o+'.record.json'],capture_output=True,text=True)
        if r.returncode: res['cond'][c]={'error':r.stderr}; print(fid,c,r.stderr); continue
        sch=json.load(open(o+'.schedule.json')); rec=json.load(open(o+'.record.json'))
        clause={}
        for q in rec['queries']:
            for s in q['set']: clause[(q['t_us'],s['pid'])]=s['clause']
        # replay: starts and entries in order, a parent before its child
        val={}; hist=collections.defaultdict(list)
        starts=sorted(P,key=lambda x:(P[x]['t_arrive'],x)); i=0
        def start(t):
            nonlocal i
            while i<len(starts) and P[starts[i]]['t_arrive']<=t:
                x=starts[i]; p=P[x]; par=val.get(p['ppid'],(0,'normal'))
                val[x]=(p.get('nice',par[0]),p.get('policy',par[1])); hist[x].append((p['t_arrive'],val[x],'start')); i+=1
        for e in sch['schedule']:
            start(e['t_us'])
            for s in e['set']:
                x=s['pid']; v=(s.get('nice',val[x][0]),s.get('policy',val[x][1])); val[x]=v
                if hist[x][-1][0]==e['t_us']: hist[x].pop()
                hist[x].append((e['t_us'],v,clause[(e['t_us'],x)]))
        start(dur)
        out={}
        for w,(lab,pids) in works.items():
            out[w]={'label':lab,'procs':[{'pid':x,'name':P[x]['name'],'cmd':P[x]['cmdline'][:90],'threads':threads[x],'default':default(x),'own':own(x),'depart':P[x].get('t_depart'),
               'hist':[(t,v,side(v,default(x)),cl) for t,v,cl in hist[x]]} for x in pids]}
        res['cond'][c]=out
    return res
if __name__=='__main__':
    IDX={f['id']:f for f in d}
    todo=[(f'{S}/files/{i}.workload.json',i) for i in IDS] if sys.argv[1]=='mine' else \
         [(EX+'/'+n,n[:-14]) for n in sorted(os.listdir(EX)) if n.endswith('.workload.json') and os.path.getsize(EX+'/'+n)<1.1e9 and IDX[n[:-14]]['jobs']]
    json.dump([run(*x) for x in todo],open(f'{S}/{sys.argv[1]}.json','w'),indent=1)
