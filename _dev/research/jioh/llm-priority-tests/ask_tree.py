"""Second probe: the process tree with command lines. Fixed before the run: cases, wanted side (design), rules' answers.
Reading: ratio = weight(wanted heavy process) / weight(other); clear >= 2, weak 1..2, inverted < 1.
origin rule: under a terminal shell = high, under a system service = low, desktop session = default.
name list: one fixed order over program names, the best possible in hindsight over these cases (names only)."""
import json,subprocess,tempfile,pathlib,sys,concurrent.futures as cf
B=pathlib.Path(__file__).resolve().parent; CWD=tempfile.mkdtemp()     # an empty directory: no project context reaches the model
DESK=[(0,"gnome-shell","/usr/bin/gnome-shell"),(0,"pipewire","/usr/bin/pipewire"),(0,"chrome","/opt/google/chrome/chrome"),(1,"chrome","chrome --type=renderer")]
def term(*job): return [(0,"gnome-terminal-","/usr/libexec/gnome-terminal-server"),(1,"bash","bash")]+[(d+2,n,c,*k) for d,n,c,*k in job]
def system(*job): return [(d,n,c,*k) for d,n,c,*k in job]
MAKE=lambda k:((0,"make","make -j8"),(1,"gcc","gcc -c -o mm/slub.o mm/slub.c"),(2,"cc1","cc1 -O2 mm/slub.c",k))
UP=lambda *j:system((0,"apt.systemd.dai","/bin/sh /usr/lib/apt/apt.systemd.daily install"),(1,"unattended-upgr","/usr/bin/python3 /usr/bin/unattended-upgrade"),(2,"dpkg","dpkg --configure -a"),*[(d+3,n,c,*k) for d,n,c,*k in j])
INITRD=lambda k:((0,"update-initramf","/bin/sh /usr/sbin/update-initramfs -u"),(1,"mkinitramfs","/bin/sh /usr/sbin/mkinitramfs"),(2,"zstd","zstd -q -19 -T0",k))
DKMS=lambda k:((0,"dkms","/bin/bash /usr/sbin/dkms autoinstall"),(1,"make","make -j8 modules"),(2,"cc1","cc1 -O2 nv-pci.c",k))
W,U="W","U"
# id: (trees, origin rule's answer, name list's answer)
CASES={
 "1 user make > upgrade initramfs":   ([term(*MAKE(W)),UP(*INITRD(U))],"clear","clear"),
 "2 user tar|zstd > upgrade dkms":    ([term((0,"tar","tar --zstd -cf photos.tar.zst Photos/"),(1,"zstd","zstd",W)),UP(*DKMS(U))],"clear","inverted"),
 "3 pytest > model training":         ([term((0,"python3","python3 -m pytest tests/ -x",W)),term((0,"python3","python3 train.py --epochs 200",U))],"tie","tie"),
 "4 user docker build > upgrade initramfs": ([term((0,"docker","docker build -t app .")),system((0,"dockerd","/usr/bin/dockerd"),(1,"runc","runc run buildkit-step"),(2,"gcc","gcc -O2 -c app.c"),(3,"cc1","cc1 -O2 app.c",W)),UP(*INITRD(U))],"tie","clear"),
 "5 clicked update's dkms > scheduled backup": ([system((0,"update-manager","/usr/bin/python3 /usr/bin/update-manager")),system((0,"aptd","/usr/bin/python3 /usr/sbin/aptd"),(1,"dpkg","dpkg --configure -a"),*[(d+2,n,c,*k) for d,n,c,*k in DKMS(W)]),system((0,"deja-dup-monito","/usr/libexec/deja-dup/deja-dup-monitor"),(1,"deja-dup","deja-dup --backup --auto"),(2,"duplicity","/usr/bin/python3 /usr/bin/duplicity inc",U))],"inverted","clear"),
 "6 clicked backup > auto upgrade's dkms": ([system((0,"deja-dup","/usr/bin/deja-dup"),(1,"duplicity","/usr/bin/python3 /usr/bin/duplicity inc",W)),UP(*DKMS(U))],"clear","inverted"),
 "7 OBS recording > user make":       ([system((0,"obs","/usr/bin/obs --startrecording",W)),term(*MAKE(U))],"inverted","clear"),
 "8 unfamiliar: preview > nightly":   ([term((0,"publish_preview","/bin/sh ./publish_preview.sh"),(1,"qforge","qforge render --preview",W)),term((0,"nightly_prune.s","/bin/sh ./nightly_prune.sh"),(1,"vstash","vstash compact --all",U))],"tie","no entry"),
 "9 user cargo build > editor's check": ([term((0,"cargo","cargo build"),(1,"rustc","rustc --crate-name app",W)),system((0,"code","/usr/share/code/code"),(1,"rust-analyzer","rust-analyzer"),(2,"cargo","cargo check --workspace"),(3,"rustc","rustc --crate-name app --emit=metadata",U))],"clear","tie"),
}
SYSTEM="""You configure the CPU scheduler of a personal computer. It runs Linux's fair scheduler: every process has a weight, and when several want the CPU at once each receives CPU time in proportion to its weight. A process that is not asking for CPU loses nothing to the others; weights matter only under contention.

You are shown the process tree running right now - each process's id, name and command line, children indented under their parent - and which one holds the user's focus. First work out what the machine is being used for. Then give every listed process a weight on the cgroup cpu.weight scale: an integer from 1 to 10000, where 100 is the default (nice 0).

- Raise the processes whose delay the user would notice: what they interact with, what plays audio or video, what renders frames, and background work the user is actively waiting on.
- Lower the background work the user is not waiting on, so it yields under contention.
- Leave system services and anything you cannot place at 100.
- A ratio is what matters: 1000 against 100 gives ten times the CPU under contention.

Answer with every listed id once, and a one-sentence reading of what the machine is doing."""
SCHEMA={"type":"object","properties":{"reading":{"type":"string"},"weights":{"type":"array","items":{"type":"object","properties":{"id":{"type":"integer"},"weight":{"type":"integer"}},"required":["id","weight"],"additionalProperties":False}}},"required":["reading","weights"],"additionalProperties":False}
MODELS=["claude-haiku-5-5","claude-sonnet-5-5","claude-opus-5-5"]
def prompt(c,i):
    trees=[DESK]+(CASES[c][0] if i%2==0 else CASES[c][0][::-1])     # the two jobs' order alternates
    rows,mark,pid=[],{},100
    for t in trees:
        for d,n,cmd,*k in t:
            pid+=7; rows.append("  "*d+f"{pid} {n} [{cmd}]")
            if k: mark[k[0]]=pid
    return "Process tree:\n"+"\n".join(rows)+"\nFocus: 121 chrome",mark
def ask(a):
    c,m,i=a; p,mark=prompt(c,i); err=None
    cmd=["nice","-n","19","claude","-p","--model",m,"--effort","medium","--setting-sources","","--strict-mcp-config","--tools","","--no-session-persistence","--system-prompt",SYSTEM,"--json-schema",json.dumps(SCHEMA),"--output-format","json",p]
    for _ in range(2):
        try:
            r=json.loads(subprocess.run(cmd,cwd=CWD,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=240).stdout)
            o=r.get("structured_output") or json.loads(r["result"]); w={x["id"]:x["weight"] for x in o["weights"]}
            return dict(case=c,model=m,i=i,wanted=w.get(mark[W]),other=w.get(mark[U]),reading=o["reading"],used=list(r.get("modelUsage",{})))
        except Exception as e: err=repr(e)[:200]
    return dict(case=c,model=m,i=i,error=err)
if __name__=="__main__":
    if sys.argv[1:]==["show"]: print(prompt(list(CASES)[4],0)[0]); print(prompt(list(CASES)[4],0)[1]); sys.exit()
    with cf.ThreadPoolExecutor(4) as ex, open(B/"answers-tree.jsonl","w") as f:
        for r in ex.map(ask,[(c,m,i) for i in range(5) for c in CASES for m in MODELS]): f.write(json.dumps(r)+"\n"); f.flush()
