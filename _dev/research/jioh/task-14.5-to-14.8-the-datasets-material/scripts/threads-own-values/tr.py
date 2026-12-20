import json,gzip,glob,os,collections,re
pat=re.compile(r'disk\$|SDLHotplug|KMS|pw-data|CContentUpdate|CGenericAsync|COfflineMess|dpkg|apt-check')
agg=collections.defaultdict(lambda:[0,0,0,0])  # nfiles, run_us, proc_total_us, entry_total
for f in sorted(glob.glob('dataset/threads/*.json.gz')):
    fam=re.sub(r'-r\d+\.json\.gz$','',os.path.basename(f))
    d=json.load(gzip.open(f))
    for ph,v in d['phases'].items():
        procs=v['procs']; tot=collections.Counter(); hits={}
        for t in v['threads']:
            us=sum(r[2] for r in t["runs"])
            tot[t['proc']]+=us
            name=t['key'][2] if len(t['key'])>2 else str(t['key'])
            if pat.search(str(t['key'])): hits.setdefault((procs[t['proc']]['comm'],name),[]).append((t['proc'],us))
        alltot=sum(tot.values())
        for (pc,n),lst in hits.items():
            a=agg[(fam,ph,pc,n)]; a[0]+=1; a[1]+=sum(u for _,u in lst); a[2]+=sum(tot[p] for p in set(p for p,_ in lst)); a[3]+=alltot
for k,v in sorted(agg.items()):
    print(k, 'records',v[0],'run_us',v[1],'proc_total',v[2], 'pct_proc %.4f'%(100*v[1]/v[2] if v[2] else 0),'pct_entry %.4f'%(100*v[1]/v[3] if v[3] else 0))
