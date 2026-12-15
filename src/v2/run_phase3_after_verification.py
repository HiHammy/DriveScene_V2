"""Start approved independent evaluation only after verified extraction."""
import fcntl,json,os,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PREP=ROOT/"results/v2/phase3_trainval_preparation"
OUT=ROOT/"results/v2/phase3_independent_validation"
OUT.mkdir(parents=True,exist_ok=True)
STATUS=OUT/"handoff_status.json"
def status(state,**kwargs):
    tmp=STATUS.with_suffix(".tmp")
    tmp.write_text(json.dumps({"state":state,"time_unix":time.time(),**kwargs},indent=2))
    tmp.replace(STATUS)
def main():
    with (OUT/"handoff.lock").open("w") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        status("waiting_for_verification")
        start=time.monotonic();last=0
        while True:
            a=PREP/"dataset_verification.json"
            b=PREP/"frozen_independent_validation_scenes.json"
            if a.exists() and b.exists():
                try:
                    v=json.loads(a.read_text());m=json.loads(b.read_text())
                except json.JSONDecodeError:
                    time.sleep(5);continue
                if not v.get("complete"):
                    status("blocked",reason="dataset verification failed");raise SystemExit(1)
                if len(m)==v["independent_validation_scenes"] and v["independent_validation_samples"]>0:break
            if time.monotonic()-start>4*3600:
                status("blocked",reason="verification did not complete within four hours");raise SystemExit(1)
            if time.monotonic()-last>60:
                print("Waiting for dataset verification...",flush=True);last=time.monotonic()
            time.sleep(5)
        status("evaluating",scenes=len(m),frames=v["independent_validation_samples"])
        print(f"Verification PASS; launching {len(m)} scenes, {v['independent_validation_samples']} frames",flush=True)
        with (OUT/"benchmark.log").open("a",buffering=1) as log:
            result=subprocess.run([sys.executable,"-u",str(ROOT/"src/v2/evaluate_phase3_independent_validation.py")],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        if result.returncode or not (OUT/"summary.json").is_file():
            status("failed",returncode=result.returncode);raise SystemExit(result.returncode or 1)
        status("complete",summary=str(OUT/"summary.json"));print("Independent benchmark complete",flush=True)
if __name__=="__main__":main()
