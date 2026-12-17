"""Claude on the same 18 inputs, every process given a nice value. Test 2's prompt with the scale changed, nothing else."""
import json,pathlib,subprocess,tempfile,sys,concurrent.futures as cf
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/"llm-priority-tests"))
from ask_tree import SYSTEM,CASES,MODELS,prompt,W,U
CWD=tempfile.mkdtemp()
S=SYSTEM.replace("every process has a weight, and when several want the CPU at once each receives CPU time in proportion to its weight","every process has a nice value, and when several want the CPU at once each receives CPU time by its nice value, about 1.25 times more for each step lower")
S=S.replace("weights matter only under contention","nice values matter only under contention").replace("give every listed process a weight on the cgroup cpu.weight scale: an integer from 1 to 10000, where 100 is the default (nice 0)","give every listed process a nice value: an integer from -20, the highest priority, to 19, the lowest, where 0 is the default")
S=S.replace("cannot place at 100.","cannot place at 0.").replace("- A ratio is what matters: 1000 against 100 gives ten times the CPU under contention.","- A difference is what matters: 10 steps give about ten times the CPU under contention.")
assert "weight" not in S, S
SC={"type":"object","properties":{"reading":{"type":"string"},"nices":{"type":"array","items":{"type":"object","properties":{"id":{"type":"integer"},"nice":{"type":"integer"}},"required":["id","nice"],"additionalProperties":False}}},"required":["reading","nices"],"additionalProperties":False}
def ask(a):
    c,m,i=a; p,mark=prompt(c,i); err=None
    cmd=["claude","-p","--model",m,"--effort","medium","--setting-sources","","--strict-mcp-config","--tools","","--no-session-persistence","--system-prompt",S,"--json-schema",json.dumps(SC),"--output-format","json",p]
    for _ in range(2):
        try:
            r=json.loads(subprocess.run(cmd,cwd=CWD,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=240).stdout)
            o=r.get("structured_output") or json.loads(r["result"]); n={x["id"]:x["nice"] for x in o["nices"]}
            return dict(case=c,model=m,i=i,w=n.get(mark[W]),u=n.get(mark[U]),chrome=n.get(121),reading=o["reading"],api_ms=r.get("duration_api_ms"),used=list(r.get("modelUsage",{})))
        except Exception as e: err=repr(e)[:200]
    return dict(case=c,model=m,i=i,error=err)
if __name__=="__main__":
    with cf.ThreadPoolExecutor(4) as ex,open(pathlib.Path(__file__).resolve().parent/"answers-claude-nice.jsonl","w") as f:
        for r in ex.map(ask,[(c,m,i) for i in (0,1) for c in CASES for m in MODELS]): f.write(json.dumps(r)+"\n"); f.flush()
