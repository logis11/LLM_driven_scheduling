import sys,csv,collections,glob,os
base=sys.argv[1]
for f in sorted(glob.glob(base+'/**/classes.tsv',recursive=True)):
    subj=os.path.relpath(f,base)
    c=collections.Counter(); kern=0
    with open(f) as fh:
        r=csv.DictReader(fh,delimiter='\t')
        seen=set()
        for row in r:
            if row['event']!='new': continue
            key=(row['tid'])
            if row['pid']=='2' or row['ppid']=='2': kern+=1; continue
            if row['policy'] in ('0',) and row['nice']=='0': continue
            c[(row['proc_comm'],row['comm'],row['policy'],row['rt_priority'],row['nice'])]+=1
    print('==',subj)
    for k,v in sorted(c.items()): print('  ',k,v)
