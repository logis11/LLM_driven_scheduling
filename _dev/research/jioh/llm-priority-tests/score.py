"""score.py — README.md's counts, from the stored answers. clear >= 2, inverted < 1, weak between (equal weights are weak)."""
import collections,json,pathlib
B=pathlib.Path(__file__).resolve().parent
# the wanted and the other program of each names case, to read answers that copied the count into the name: "cc1 (x8)"
import ask_names
for f in ("answers-names","answers-names-flip","answers-tree"):
    G=collections.defaultdict(collections.Counter); T=collections.defaultdict(collections.Counter); fixed=0
    for l in open(B/f"{f}.jsonl"):
        r=json.loads(l); w,u=r["wanted"],r["other"]
        if w is None or u is None:
            names={k.split(" (x")[0]:v for k,v in r["weights"].items()}; _,a,b=ask_names.CASES[r["case"]]; w,u=names[a],names[b]; fixed+=1
        k="clear" if w/u>=2 else "inverted" if w<u else "weak"; G[r["case"],r["model"]][k]+=1; T[r["model"]][k]+=1
    print(f"\n## {f} (names read without their count: {fixed})")
    for (c,m),k in sorted(G.items()): print(f"{c:50s} {m[7:]:11s} {dict(k)}")
    for m,k in T.items(): print("total",m,dict(k),"cases clear in all five:",sum(v["clear"]==5 for (c,n),v in G.items() if n==m))
