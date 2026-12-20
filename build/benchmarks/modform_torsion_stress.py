"""Conservative 30-second process budget for certified full spaces."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

n,k,prime=map(int,sys.argv[1:])
script=Path(__file__).with_name("modform_torsion.py")
with tempfile.TemporaryDirectory() as tmp:
    target=Path(tmp)/"basis.txt"
    cmd=[sys.executable,str(script),str(n),str(k),"--worker","torsion",
         "--prime",str(prime),"--output",str(target),"--overlay"]
    t=perf_counter()
    try:
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=30)
        print(r.stdout,end="",flush=True)
        status="certified" if r.returncode==0 and target.exists() else "error"
        print(json.dumps(dict(record="stress",N=n,k=k,prime=prime,
               status=status,process_seconds=perf_counter()-t,error=r.stderr[-1500:])),flush=True)
    except subprocess.TimeoutExpired as e:
        out=e.stdout or b""
        print(out.decode(errors="replace") if isinstance(out,bytes) else out,end="",flush=True)
        print(json.dumps(dict(record="stress",N=n,k=k,prime=prime,
               status="timeout",budget=30,process_seconds=perf_counter()-t)),flush=True)
