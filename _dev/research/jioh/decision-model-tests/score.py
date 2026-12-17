"""score.py — README.md's counts, from the stored answers. A situation is right only when both answers are right."""
import json,collections,pathlib,statistics
B=pathlib.Path(__file__).resolve().parent
WEIGHT=dict(zip(range(-20,20),[88761,71755,56483,46273,36291,29154,23254,18705,14949,11916,9548,7620,6100,4904,3906,3121,2501,1991,1586,1277,1024,820,655,526,423,335,272,215,172,137,110,87,70,56,45,36,29,23,18,15]))   # kernel/sched/core.c, sched_prio_to_weight
read=lambda f:[json.loads(l) for l in open(B/f"{f}.jsonl")]
steps=lambda d:"right" if d>=4 else "weak" if d>=0 else "inverted"
def kinds(r):
    w,u=r["yield_w"]>=.5,r["yield_u"]>=.5; d=r["level_w"]-r["level_u"]; p=[r["pair_a"]>.5,r["pair_b"]>.5]
    return dict(nice40=steps(r["nice40_u"]-r["nice40_w"]),nice5=steps(r["nice5_u"]-r["nice5_w"]),
        **{"yield":"right" if u and not w else "inverted" if w and not u else "weak"},
        level="right" if d>0 else "weak" if d==0 else "inverted",
        pair="right" if all(p) else "inverted" if not any(p) else "weak")
def count(name,rows,f):
    C=collections.OrderedDict()
    for r in rows: C.setdefault(r["case"],[]).append(f(r))
    for q in next(iter(C.values()))[0]:
        n=collections.Counter(k[q] for v in C.values() for k in v)
        print(f"{name:18s} {q:7s} situations right {sum(all(k[q]=='right' for k in v) for v in C.values())}/9   answers {dict(n)}")
for m in ("typical-small","typical-medium","laya","laya-long","laya-typed","laya-typed-long"):
    R=read("answers-"+m); count(m,R,kinds); print(f"{'':18s} seconds for one input's ten questions, median {statistics.median(r['seconds'] for r in R):.1f}")
R=read("answers-claude-nice"); T=[json.loads(l) for l in open(B.parent/"llm-priority-tests"/"answers-tree.jsonl")]
for m in ("claude-opus-5-5","claude-sonnet-5-5","claude-haiku-5-5"):
    X=[r for r in R if r["model"]==m]; count(m,X,lambda r:dict(nice40=steps(r["u"]-r["w"]))); print(f"{'':18s} API seconds, median {statistics.median(r['api_ms'] for r in X)/1000:.1f}")
    for c in dict.fromkeys(r["case"] for r in X):
        print(f"    {c:42s} ratio, median: weight scale {statistics.median(r['wanted']/r['other'] for r in T if (r['model'],r['case'])==(m,c)):6.1f}   nice {statistics.median(WEIGHT[r['w']]/WEIGHT[r['u']] for r in X if r['case']==c):6.1f}")
