"""The speed measurement's main runs read by the plan's rules (_dev/docs/plan/jioh/llm-priority-speed-measurement.md).

    report.py collect <dir of downloaded artifacts>   each job's figures, to results.jsonl
    report.py                                         the tables and the verdicts from results.jsonl

harm = the main measure under the Linux default minus alone; a condition's share of the harm removed = (default -
condition) / harm. "Nothing to measure": a harm under 5 % of the completion time alone, or under 1 %p of frames. A
condition that sets every program alike is the default's value. A recording job whose OBS alone lags over 1 % of its
frames gives no verdict.
"""
import json, pathlib, statistics as st, sys
HERE=pathlib.Path(__file__).resolve().parent; ORDER=["alone","default","focus","origin","catalogue","llm","idle"]; RULES=ORDER[2:5]
def collect(root):
    rows=[]
    for f in sorted(pathlib.Path(root).glob("*/result.json")):
        d=json.loads(f.read_text()); job=dict(situation=d["situation"],repeat=d["repeat"],cpus=d["cpus"],cpu_model=d["cpu_model"],kernel=d["kernel"],started_utc=d["started_utc"],order=d["order"],conditions={})
        for r in d["results"]:
            cpu={k.split("-")[1]:round(v,2) for k,v in r["cpu"]["cpu_s"].items()}; k=r["key_ms"] or {}; w=r.get("waited_cpu") or []
            c=dict(setting=r["setting"],wall_s=round(r["cpu"]["wall_s"],2),cpu_s=cpu,steal=round(r["cpu"]["host_steal_share"],4),other_ran=r["other_ran_throughout"],
                   keys=k.get("n"),sent=len(r["sent"]),key_p95_ms=k.get("p95") and round(k["p95"],1),key_over_100ms=k.get("over_100ms"))
            if d["situation"]=="B": c.update(lagged=r["renderSkippedFrames"]/r["renderTotalFrames"],skipped=r["outputSkippedFrames"]/max(1,r["outputTotalFrames"]),recorded=bool(r["recording"]["files"]))
            else: c.update(done_s=round(r["done_s"],2),rc=r["waited_rc"],capped=r["capped"],waited_cpu_s=w and round(w[1],2),waited_share=w and round(w[1]/w[0],3))
            job["conditions"][r["condition"]]=c
        rows.append(job)
    (HERE/"results.jsonl").write_text("".join(json.dumps(r)+"\n" for r in rows)); print(len(rows),"jobs")
def main_value(j,c):
    r=j["conditions"].get(c) or j["conditions"]["default"]; return r["lagged"] if j["situation"]=="B" else r["done_s"]
def verdict(j):
    v={c:main_value(j,c) for c in ORDER}; harm=v["default"]-v["alone"]
    if j["situation"]=="B" and v["alone"]>.01: return None,"OBS alone lags: not used",{}
    if harm<(.01 if j["situation"]=="B" else .05*v["alone"]): return harm,"nothing to measure",{}
    cut={c:(v["default"]-v[c])/harm for c in ORDER[2:]}
    if cut["llm"]<.5: return harm,"the LLM does not reduce it",cut
    return harm,("the LLM wins" if all(cut["llm"]-cut[c]>=.1 for c in RULES) else "similar to a rule"),cut
def show():
    jobs=[json.loads(l) for l in open(HERE/"results.jsonl")]; pc=lambda x:f"{100*x:.1f}"
    for s in "ABC":
        js=sorted((j for j in jobs if j["situation"]==s),key=lambda j:j["repeat"])
        if not js: continue
        unit=(lambda x:f"{100*x:.1f} %") if s=="B" else (lambda x:f"{x:.1f} s"); read=[verdict(j) for j in js]
        print(f"\n## {s}\n\n| condition | "+" | ".join(f"r{j['repeat']}" for j in js)+" | median | harm removed, median (range) | keys over 100 ms, % | key P95, ms | waited-for job's CPU share |\n|---|"+"---|"*(len(js)+5))
        for c in ORDER:
            v=[main_value(j,c) for j in js]; r=[j["conditions"].get(c) for j in js]; have=all(r); cut=[x[2][c] for x in read if c in x[2]]
            share=[q["cpu_s"]["obs"]/q["wall_s"] if s=="B" else q["waited_share"] for q in r] if have else []
            print(f"| {c}{'' if have else ' (= default)'} | "+" | ".join(map(unit,v))+f" | {unit(st.median(v))} | "+(f"{100*st.median(cut):.0f} % ({100*min(cut):.0f} to {100*max(cut):.0f})" if cut and c!='default' else "")+" | "+(" / ".join(pc(q["key_over_100ms"]) for q in r) if have else "")+" | "+(" / ".join(f"{q['key_p95_ms']:.0f}" for q in r) if have else "")+" | "+(f"{st.median(share):.2f}" if share else "")+" |")
        names=[x[1] for x in read]; print("\nper repeat:",names,"->",names[0] if len(set(names))==1 and len(names)==5 else "MIXED")
        print("browser harm over default >= 1 %p:",[j["conditions"]["llm"]["key_over_100ms"]-j["conditions"]["default"]["key_over_100ms"]>=.01 for j in js])
        print("CPU:",[j["cpu_model"] for j in js]); bad=[(j["repeat"],c) for j in js for c,r in j["conditions"].items() if r["other_ran"] is False or r.get("rc") or r.get("capped") or r["keys"] is None or r.get("recorded") is False]
        print("not as planned (repeat, condition):",bad); 
        if s=="B": print("frames skipped in encoding, %:",{c:[pc(j["conditions"][c]["skipped"]) for j in js if c in j["conditions"]] for c in ORDER})
if __name__=="__main__": collect(sys.argv[2]) if sys.argv[1:2]==["collect"] else show()
