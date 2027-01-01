import json,os
R='/Users/jiohin/Desktop/future-of-sw/LLM_driven_shceduling'
d=json.load(open(R+'/dataset/build.index.json'))['files']; ids={f['id']:f for f in d}
none=['build-terminal','train-terminal','archive-terminal','transcode-terminal','upgrade-terminal','upgrade-terminal+module-build-terminal','backup-now','index','backup','upgrade','upgrade+module-build','package-lists','snap-refresh']
ed=['build-editor','train-editor','archive-editor','transcode-editor','upgrade-editor','upgrade-editor+module-build-editor']
IDS=[f'none--{j}--alone' for j in none]+[f'writer--{j}--alone' for j in none+ed+['export']]+[f'code--{j}--alone' for j in ed]+['kdenlive--export--alone']
assert all(i in ids for i in IDS)
