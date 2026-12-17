"""Claude Opus 5.5's weights for the speed measurement's three situations, asked on the process trees the trial runs
recorded. Plan: _dev/docs/plan/jioh/llm-priority-speed-measurement.md. The system prompt, the answer's schema and the
CLI call are the tree test's (../llm-priority-tests/ask_tree.py).

    ask_recorded.py show <A|B|C>    the prompt
    ask_recorded.py ask             five answers per situation, to answers-recorded.jsonl
    ask_recorded.py weights         the weights the measurement applies

From a recorded tree to the prompt, fixed before the first question:
- the measuring tools, Xvfb and the key driver, are left out, and gnome-shell and pipewire stand in the desktop's place;
- a job the user starts in a terminal hangs under gnome-terminal-server and its bash; Chrome, OBS and the upgrade's
  service stand at the top, as on a desktop;
- every other process keeps its recorded id, name, parent and command line, the command line cut at 160 characters;
- the focus is Chrome's first process; the two competing jobs' order alternates from one question to the next.

From the answers to the weights: a program's weight in one answer is the median over its processes of that name, and the
weight applied is the median of the five. A job takes the weight of the program its CPU time goes to: python3 for pytest
and for the training, obs for the recording, cc1 for both builds, zstd for the archive. Chrome takes that of the process
holding the focus.
"""
import concurrent.futures as cf, json, pathlib, statistics as st, subprocess, sys
HERE=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(HERE.parent/"llm-priority-tests"))
from ask_tree import CWD,SCHEMA,SYSTEM  # noqa: E402
MODEL="claude-opus-5-5"; CUT=160; TREES=json.loads((HERE/"recorded-trees.json").read_text())
# situation: (waited-for job, other job), each (scope, started in a terminal, program its CPU time goes to)
JOBS={"A":(("probe-waited",True,"python3"),("probe-train",True,"python3")),
      "B":(("probe-obs",False,"obs"),("probe-build",True,"cc1")),
      "C":(("probe-waited",True,"zstd"),("probe-upgrade",False,"cc1"))}
def block(s,scope,terminal,base):
    rows=[t for t in TREES[s] if t[4].startswith(scope+"-")]; ids={t[0] for t in rows}; out=[]
    if terminal: out+=[(0,base,"gnome-terminal-","/usr/libexec/gnome-terminal-server"),(1,base+1,"bash","bash")]
    def walk(parent,depth):
        for pid,ppid,_,name,_,cmd in rows:
            if (ppid==parent) if parent else (ppid not in ids): out.append((depth,pid,name,cmd[:CUT])); walk(pid,depth+1)
    walk(None,2 if terminal else 0); return out
def prompt(s,i):
    jobs=[block(s,scope,term,base) for (scope,term,_),base in zip(JOBS[s],(2300,2400))]
    web=block(s,"probe-chrome",False,0)
    rows=[(0,1810,"gnome-shell","/usr/bin/gnome-shell"),(0,1822,"pipewire","/usr/bin/pipewire"),*web]+[r for j in (jobs if i%2==0 else jobs[::-1]) for r in j]
    focus=next(r for r in web if r[2]=="chrome")[1]
    return "Process tree:\n"+"\n".join("  "*d+f"{p} {n} [{c}]" for d,p,n,c in rows)+f"\nFocus: {focus} chrome",focus,[r[1] for r in rows]
def ask(a):
    s,i=a; text,_,ids=prompt(s,i); err=None
    cmd=["claude","-p","--model",MODEL,"--effort","medium","--setting-sources","","--strict-mcp-config","--tools","","--no-session-persistence","--system-prompt",SYSTEM,"--json-schema",json.dumps(SCHEMA),"--output-format","json",text]
    for _ in range(2):      # a second try only for an answer that cannot be read or leaves a process out
        try:
            r=json.loads(subprocess.run(cmd,cwd=CWD,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=600).stdout)
            o=r.get("structured_output") or json.loads(r["result"]); w={x["id"]:x["weight"] for x in o["weights"]}
            assert set(w)>=set(ids),f"left out {sorted(set(ids)-set(w))}"
            return dict(situation=s,i=i,reading=o["reading"],weights=w,api_ms=r.get("duration_api_ms"),used=list(r.get("modelUsage",{})))
        except Exception as e: err=repr(e)[:300]
    return dict(situation=s,i=i,error=err)
def weights():
    out={"source":f"{MODEL}, effort medium, five answers per situation on the trial runs' recorded process trees: _dev/research/jioh/llm-priority-speed/ask_recorded.py"}
    answers=[json.loads(l) for l in open(HERE/"answers-recorded.jsonl")]
    for s in JOBS:
        per={"chrome":[],"waited":[],"other":[]}
        for a in (a for a in answers if a["situation"]==s):
            w={int(k):v for k,v in a["weights"].items()}; per["chrome"].append(w[prompt(s,a["i"])[1]])
            for k,(scope,_,name) in zip(("waited","other"),JOBS[s]): per[k].append(st.median(w[t[0]] for t in TREES[s] if t[4].startswith(scope+"-") and t[3]==name))
        assert len(per["chrome"])==5; out[s]={k:round(st.median(v)) for k,v in per.items()}; print(s,per,file=sys.stderr)
    print("{\n"+",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k,v in out.items())+"\n}")
if __name__=="__main__":
    if sys.argv[1]=="show": print(prompt(sys.argv[2],0)[0])
    elif sys.argv[1]=="weights": weights()
    else:
        with cf.ThreadPoolExecutor(3) as ex, open(HERE/"answers-recorded.jsonl","w") as f:
            for r in ex.map(ask,[(s,i) for i in range(5) for s in JOBS]): f.write(json.dumps(r)+"\n"); f.flush()
