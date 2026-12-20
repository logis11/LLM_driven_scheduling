import json,glob,os,sys,collections
def runsum(prog,dur=None):
    s=0; loops=[]
    for op in prog:
        o=op['op']
        if o=='RUN': s+=op['us']
        elif o=='LOOP':
            b,_=runsum(op['body'])
            c=op.get('count')
            if c=='unbounded':
                per=[x.get('period_us') for x in op['body'] if x['op']=='TIMER']
                if per and dur: n=dur//per[0]; s+=b*n; loops.append(('unb',b,per[0],n))
                else: loops.append(('unb-nocount',b))
            else: s+=b*c; loops.append((c,b))
    return s,loops
out=[]
for f in sorted(glob.glob('dataset/build/coreset-single/*.workload.json')):
    fid=os.path.basename(f)[:-len('.workload.json')]
    if '@' in fid: continue
    d=json.load(open(f))
    for e in d['events']:
        if e['op']!='arrive': continue
        dur=(e['depart']-e['t']) if 'depart' in e else None
        s,l=runsum(e['program'],dur)
        st=e.get('spawn_table',[])
        cs=sum(runsum(c['program'])[0] for c in st)
        out.append(dict(file=fid,id=e['id'],name=e['name'],process=e.get('process'),cls=e['declared_class'],t=e['t'],depart=e.get('depart'),run=s,loops=l,nchild=len(st),childrun=cs,last=[x['op'] for x in e['program'][-2:]]))
json.dump(out,open(sys.argv[1],'w'))
print(len(out))
