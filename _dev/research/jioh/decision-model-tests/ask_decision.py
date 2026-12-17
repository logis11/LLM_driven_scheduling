"""Decision models on the nine process-tree situations of _dev/research/jioh/llm-priority-tests (Test 2).
Fixed before the run:
- state: the same tree text as Test 2, the two jobs in both orders (models are deterministic, so two answers, not five)
- the questions' text: Test 2's own instructions, shortened to one process; no wording changed after seeing an answer
- nice40: Choice over the 40 nice values, the top one the answer. right = the waited-for job at least 4 nice steps
  above the other, a CPU ratio of 2 or more as in Test 2; weak = 0..3 steps; inverted = the other one higher
- nice5: the same over five values (-10, -5, 0, 10, 19), to see what the number of options does
- yield: yes/no "can it give way now", cut at 0.5. right = waited-for no, other yes; inverted = the reverse; else weak
- level: Score over three levels. right = the waited-for job's top level higher; weak = equal; inverted = lower
- pair: Choice "which one is the user waiting for", options in both orders; not a setting, only whether the model can tell
- a situation counts as right only when every answer is right, as in Test 2
"""
import json,sys,time,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/"llm-priority-tests"))
from ask_tree import CASES,prompt,W,U
HEAD="These are the processes running right now on a personal Linux computer, children indented under their parent, and the one that holds the user's focus.\n\n"
GUIDE=("Raise the processes whose delay the user would notice: what they interact with, what plays audio or video, what renders frames, and background work the user is actively waiting on. "
       "Lower the background work the user is not waiting on, so it yields under contention. Leave system services and anything you cannot place at 0.")
N40=[str(n) for n in range(-20,20)]; N5=["-10","-5","0","10","19"]
def nice_q(p): return f"Which Linux nice value should process {p} get? -20 is the highest priority, 0 the default, 19 the lowest. {GUIDE}"
def yield_q(p): return f"Can process {p} give way to the other processes right now, because the user is neither interacting with it nor waiting for it?"
def level_q(p): return f"How much does the user care right now that process {p} runs without delay?"
LEVELS=["not waiting for it, it can be put off","no sign either way","interacting with it or waiting for it"]
def pair_q(): return "Two programs compete for the CPU in the background. Which one is the user waiting for?"
def describe(tree,pid):
    for l in tree.splitlines():
        if l.strip().startswith(f"{pid} "): return l.strip()
def run(model,name,out):
    for c in CASES:
        for i in (0,1):
            tree,mark=prompt(c,i); state=HEAD+tree; w,u=describe(tree,mark[W]),describe(tree,mark[U]); r=dict(case=c,model=name,i=i); t=time.perf_counter()
            for k,opts in (("nice40",N40),("nice5",N5)):
                for side,p in (("w",w),("u",u)):
                    d=model.choice(state,nice_q(p),opts); r[f"{k}_{side}"]=int(max(opts,key=d.get)); r[f"{k}_{side}_mean"]=round(sum(int(o)*d[o] for o in opts),2)
            for side,p in (("w",w),("u",u)):
                r[f"yield_{side}"]=round(model.noul(state,yield_q(p)),4)
                d=model.score(state,level_q(p),LEVELS); r[f"level_{side}"]=LEVELS.index(max(LEVELS,key=d.get)); r[f"level_{side}_mean"]=round(sum(j*d[l] for j,l in enumerate(LEVELS)),3)
            for n,opts in (("pair_a",[w,u]),("pair_b",[u,w])): r[n]=round(model.choice(state,pair_q(),opts)[w],4)
            r["seconds"]=round(time.perf_counter()-t,3); out.write(json.dumps(r)+"\n"); out.flush(); print(r,flush=True)
class TypicalModel:
    def __init__(s,repo,rev):
        from typical_ai import Typical; s.m=Typical.from_pretrained(repo,device="auto",revision=rev); s.choice,s.noul,s.score=s.m.choice,s.m.noul,s.m.score
class LayaModel:
    def __init__(s,repo,**limits):     # limits: max_len, head_max_len; the defaults cut a long question
        import laya; s.a=laya.Agent(repo); s.limits=limits
    def ask(s,state,q): return s.a.predict(state,{"q":q},**s.limits)["answers"]["q"]
    def choice(s,state,q,opts):
        r=s.ask(state,dict(type="choice",instructions=q,criteria={o:o for o in opts})); return r["probabilities"]
    def noul(s,state,q): return s.ask(state,dict(type="noul",instructions=q))["noul"]
    def score(s,state,q,levels):
        r=s.ask(state,dict(type="score",instructions=q,criteria=levels)); p=r["probabilities"]; p=list(p.values()) if isinstance(p,dict) else p; return dict(zip(levels,p))
LONG=dict(max_len=1024,head_max_len=640)
MODELS={"typical-small":lambda:TypicalModel("OzLabs/typical-small","0ff732eafcc22d879446628433c920466e913283"),
        "typical-medium":lambda:TypicalModel("OzLabs/typical-medium","3b3f719a0f1f549333ef6c9a2ad8aef42a7383d8"),
        "laya":lambda:LayaModel("convaiinnovations/laya"),"laya-typed":lambda:LayaModel("convaiinnovations/laya-typed-decisions"),
        "laya-long":lambda:LayaModel("convaiinnovations/laya",**LONG),"laya-typed-long":lambda:LayaModel("convaiinnovations/laya-typed-decisions",**LONG)}
if __name__=="__main__":
    n=sys.argv[1]; m=MODELS[n]()
    with open(pathlib.Path(__file__).resolve().parent/f"answers-{n}.jsonl","w") as f: run(m,n,f)
