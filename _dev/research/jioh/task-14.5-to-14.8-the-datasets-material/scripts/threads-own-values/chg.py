import sys,csv,glob,collections
for f in sorted(glob.glob(sys.argv[1]+'/**/classes.tsv',recursive=True)):
    last={}; diffs=collections.Counter(); n=0
    for row in csv.DictReader(open(f,errors='replace'),delimiter='\t'):
        if row.get('event') not in ('new','change'): continue
        k=(row['pid'],row['tid']); cls=(row['policy'],row['rt_priority'],row['nice'])
        if row['event']=='change':
            n+=1
            if k in last and last[k][0]!=cls: diffs[(row['proc_comm'],row['comm'],last[k][0],cls)]+=1
        last[k]=(cls,row['comm'])
    print(f,n,dict(diffs) if diffs else 'no class change')
