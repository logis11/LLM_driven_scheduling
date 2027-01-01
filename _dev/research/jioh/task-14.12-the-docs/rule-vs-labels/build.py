import sys, concurrent.futures as cf
sys.dont_write_bytecode=True
from ids import *
sys.path.insert(0,R+'/dataset/tools')
from compile import compile_file
OUT='/private/tmp/claude-501/s/897017563696/scratchpad/rule-vs-labels/files'
def one(i): return compile_file(R,i,OUT)
if __name__=='__main__':
    m=json.load(open(R+'/dataset/build.manifest.json'))
    with cf.ProcessPoolExecutor(4) as ex:
        for r in ex.map(one,IDS):
            k=f"shapes-single/{r['id']}.workload.json"
            print(r['id'], 'artifact', r['artifacts']==m['artifacts'][k], 'body', r['bodies']==m['bodies'][k], r['errors'], flush=True)
