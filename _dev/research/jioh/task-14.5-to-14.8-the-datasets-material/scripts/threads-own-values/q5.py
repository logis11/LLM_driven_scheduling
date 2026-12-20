import json,glob,os,collections
for f in sorted(glob.glob('dataset/build/coreset-single/*.workload.json')):
    fid=os.path.basename(f)[:-len('.workload.json')]
    if '@' in fid: continue
    d=json.load(open(f))
    procs={p['id']:p for p in d.get('processes',[])}
    for e in d['events']:
        if e['op']!='arrive': continue
        st=e.get('spawn_table')
        if st:
            p=e['program']; ops=[x['op'] for x in p]
            forks=ops.count('FORK')
            chwait=[i for i,x in enumerate(p) if x['op']=='WAIT' and x.get('channel','').startswith('children:')]
            lastfork=max(i for i,o in enumerate(ops) if o=='FORK') if forks else None
            ok = chwait and lastfork is not None and chwait[-1]>lastfork and ops[-1]=='EXIT' and chwait[-1]==len(ops)-2
            flag = ('depart' in e) or not ok
            cls=collections.Counter((c['name'],c['declared_class']) for c in st)
            diff={k:v for k,v in cls.items() if k[1]!=e['declared_class']}
            print('SPAWN',fid,e['id'],e['name'],e['declared_class'],'depart' in e,'children',len(st),'forks',forks,'tail',json.dumps(p[-2:]),'FLAG' if flag else 'ok','DIFFCLASS',diff if diff else '-')
    # processes children
    for p in d.get('processes',[]):
        if 'parent' in p:
            par=procs.get(p['parent'])
            print('PCHILD',fid,p['id'],p['name'],p['declared_class'],'parent',p['parent'],par and par['declared_class'],par and par.get('t_depart'))
