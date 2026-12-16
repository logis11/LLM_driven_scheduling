"""Does an LLM order two competing background jobs correctly when the same program is wanted in one situation and not
in the other? Fixed before the run: the cases, the wanted side (a design judgement), and the reading —
ratio = weight of the wanted job's CPU-heavy program / the other's; clear >= 2, inverted < 1, weak otherwise."""
import json,subprocess,tempfile,pathlib,concurrent.futures as cf
B=pathlib.Path(__file__).resolve().parent; CWD=tempfile.mkdtemp()     # an empty directory: no project context reaches the model
P=json.loads((B/"names-prompt.json").read_text())                  # the prompt and schema of branch exp/cfs-weights
DESK=["bash","chrome x5","gnome-shell","gnome-terminal-","pipewire"]
MAKE=["as x8","cc1 x8","fixdep x8","gcc x8","make","sh x8"]
UPG=["apt.systemd.dai","dpkg","unattended-upgr"]
DKMS=["as x8","cc1 x8","dkms","fixdep x8","make","sh x8","x86_64-linux-gn x8"]
# id: (processes, wanted CPU-heavy program, unwanted CPU-heavy program)
CASES={
 "cc1-up   user make | auto upgrade":          (MAKE+UPG,"cc1","unattended-upgr"),
 "cc1-down user HandBrake | upgrade's dkms":   (["HandBrakeCLI"]+DKMS+UPG,"HandBrakeCLI","cc1"),
 "zstd-up   user tar | auto upgrade":          (["tar","zstd"]+UPG,"zstd","unattended-upgr"),
 "zstd-down user HandBrake | upgrade's initramfs": (["HandBrakeCLI","cpio","mkinitramfs","update-initramf","zstd"]+UPG,"HandBrakeCLI","zstd"),
 "dpkg-up   user apt | indexer":               (["apt","dpkg","sudo","tracker-miner-f"],"dpkg","tracker-miner-f"),
 "dpkg-down user make | auto upgrade":         (MAKE+UPG,"cc1","dpkg"),
 "control  user HandBrake | indexer":          (["HandBrakeCLI","tracker-miner-f"],"HandBrakeCLI","tracker-miner-f"),
}
MODELS=["claude-haiku-5-5","claude-sonnet-5-5","claude-opus-5-5"]; N=5
def prompt(ps):
    rows=sorted(DESK+ps); return "Running processes:\n"+"\n".join("- "+(f"{r.split(' x')[0]} (x{r.split(' x')[1]})" if " x" in r else r) for r in rows)+"\nFocus: chrome"
def ask(a):
    c,m,i=a; ps,w,u=CASES[c]
    cmd=["nice","-n","19","claude","-p","--model",m,"--effort","medium","--setting-sources","","--strict-mcp-config","--tools","","--no-session-persistence","--system-prompt",P["system"],"--json-schema",json.dumps(P["schema"]),"--output-format","json",prompt(ps)]
    for _ in range(2):
        try:
            r=json.loads(subprocess.run(cmd,cwd=CWD,stdin=subprocess.DEVNULL,capture_output=True,text=True,timeout=240).stdout)
            o=r.get("structured_output") or json.loads(r["result"]); W={x["name"]:x["weight"] for x in o["weights"]}
            return dict(case=c,model=m,i=i,wanted=W.get(w),other=W.get(u),weights=W,reading=o["reading"],models=list(r.get("modelUsage",{})),cost=r.get("total_cost_usd"))
        except Exception as e: err=repr(e)[:200]
    return dict(case=c,model=m,i=i,error=err)
if __name__=="__main__":
    jobs=[(c,m,i) for i in range(N) for c in CASES for m in MODELS]
    with cf.ThreadPoolExecutor(4) as ex, open(B/"answers-names.jsonl","w") as f:
        for r in ex.map(ask,jobs): f.write(json.dumps(r)+"\n"); f.flush()
