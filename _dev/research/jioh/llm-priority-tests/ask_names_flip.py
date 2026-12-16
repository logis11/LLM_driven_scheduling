"""The true flip: the same two CPU-heavy programs, cc1 and zstd, in the opposite order. Same reading as ask_names.py."""
import ask_names as run,json,concurrent.futures as cf
I=["cpio","mkinitramfs","update-initramf","zstd"]
run.CASES={"flip cc1>zstd  user make | upgrade's initramfs":(run.MAKE+I+run.UPG,"cc1","zstd"),
           "flip zstd>cc1  user tar | upgrade's dkms":(["tar","zstd"]+run.DKMS+run.UPG,"zstd","cc1")}
with cf.ThreadPoolExecutor(4) as ex, open(run.B/"answers-names-flip.jsonl","w") as f:
    for r in ex.map(run.ask,[(c,m,i) for i in range(5) for c in run.CASES for m in run.MODELS]): f.write(json.dumps(r)+"\n"); f.flush()
