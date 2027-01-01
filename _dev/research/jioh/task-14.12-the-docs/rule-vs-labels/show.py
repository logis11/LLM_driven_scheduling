import json,sys
S='/private/tmp/claude-501/s/897017563696/scratchpad/rule-vs-labels'
for r in json.load(open(f'{S}/{sys.argv[1]}.json')):
    print('\n##',r['id'],'focus',[(a/1e6,b/1e6,p,n) for a,b,p,n in r['focus']])
    for c,o in r['cond'].items():
        if 'error' in o: print(c,o); continue
        for w,x in o.items():
            groups={}
            for p in x['procs']:
                h=' -> '.join(f"{t/1e6:g}s {v[0]}/{v[1][0]} {s} [{cl}]" for t,v,s,cl in p['hist'])
                k=(tuple(p['default']),p['own'],h); groups.setdefault(k,[]).append(f"{p['pid']}:{p['name']}({p['threads']})")
            for (df,own,h),names in groups.items(): print(f"  {c:13} {w} <{x['label']}> def={df} own={own} {names if len(names)<6 else names[:3]+[len(names)]} :: {h}")
