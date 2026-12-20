"""Cold basis benchmarks for the fork's torsion algorithm versus Sage."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import tempfile
from time import perf_counter, process_time

def worker(n,k,extra,backend,prime,path,overlay):
    from sage.all import Gamma0, ModularForms, QQ, matrix
    from sage.version import version
    import sage.modular.modform
    if overlay:
        # Load the exact Python modules from this checkout, not a reimplementation.
        source = str(Path(__file__).resolve().parents[2] / "src/sage/modular/modform")
        sage.modular.modform.__path__.insert(0,source)
    from sage.modular.modform.torsion_basis import torsion_basis
    import sage.modular.modform.torsion_basis as implementation
    P=max(extra,int(Gamma0(n).index())*k//12+1)
    D=int(Gamma0(n).dimension_modular_forms(k))
    t=perf_counter(); c=process_time()
    M=ModularForms(n,k)
    if backend=="native":
        rows=M.q_expansion_basis(P)
    elif overlay:
        rows=torsion_basis(M,P,prime=prime,fallback=False)
    else:
        rows=M.q_expansion_basis_torsion(P,prime=prime,fallback=False)
    wall=perf_counter()-t; cpu=process_time()-c
    row=dict(N=n,k=k,P=P,dim=D,backend=backend,prime=prime,
             seconds=wall,cpu=cpu,sage=version,overlay=overlay,
             source=implementation.__file__,machine=platform.machine())
    print(json.dumps(dict(record="timing",**row)),flush=True)
    t=perf_counter()
    assert len(rows)==D, (len(rows),D)
    A=matrix(QQ,[f.padded_list(P) for f in rows])
    B=A.echelon_form()
    assert len(B.pivots())==D
    # Compare canonical matrices byte for byte, not only fingerprints.
    canonical="\n".join(",".join(str(x) for x in r) for r in B.rows())
    Path(path).write_text(canonical)
    print(json.dumps(dict(record="checked",**row,rank=D,
                          check_seconds=perf_counter()-t,
                          span=hashlib.sha256(canonical.encode()).hexdigest())),flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("N",type=int)
    p.add_argument("k",type=int)
    p.add_argument("extra",type=int,nargs="?",default=0)
    p.add_argument("--prime",type=int,default=10007)
    p.add_argument("--overlay",action="store_true")
    p.add_argument("--worker",choices=["native","torsion"])
    p.add_argument("--output")
    p.add_argument("--timeout",type=int,default=150)
    p.add_argument("--repeats",type=int,default=2)
    a=p.parse_args()
    if a.worker:
        worker(a.N,a.k,a.extra,a.worker,a.prime,a.output,a.overlay)
        return
    results=[]
    with tempfile.TemporaryDirectory() as tmp:
        files={}
        for rep in range(a.repeats):
            for backend in (("native","torsion") if rep%2==0 else ("torsion","native")):
                path=Path(tmp)/f"{backend}-{rep}.txt"
                cmd=[sys.executable,__file__,str(a.N),str(a.k),str(a.extra),
                     "--worker",backend,"--prime",str(a.prime),"--output",str(path)]
                if a.overlay:
                    cmd.append("--overlay")
                try:
                    r=subprocess.run(cmd,capture_output=True,text=True,timeout=a.timeout)
                    rows=[json.loads(line) for line in r.stdout.splitlines() if line.startswith("{")]
                    for row in rows:
                        print(json.dumps(dict(repeat=rep,**row)),flush=True)
                    if r.returncode or not path.exists():
                        print(json.dumps(dict(record="error",N=a.N,k=a.k,backend=backend,
                                              repeat=rep,error=r.stderr[-2500:])),flush=True)
                    else:
                        results.append(dict(repeat=rep,**rows[-1]))
                        files[backend,rep]=path
                except subprocess.TimeoutExpired as e:
                    # Preserve a completed timing if only verification was slow.
                    print(json.dumps(dict(record="timeout",N=a.N,k=a.k,backend=backend,
                         repeat=rep,timeout=a.timeout,partial=(e.stdout or b"").decode(errors="replace") if isinstance(e.stdout,bytes) else e.stdout)),flush=True)
        reference=next((v for (b,_),v in files.items() if b=="native"),None)
        for row in results:
            if row["backend"]=="torsion":
                match=None if reference is None else files["torsion",row["repeat"]].read_bytes()==reference.read_bytes()
                print(json.dumps(dict(record="comparison",N=a.N,k=a.k,P=row["P"],
                     repeat=row["repeat"],dim=row["dim"],equal=match)),flush=True)
                if match is False:
                    raise SystemExit("rational row spaces differ")

if __name__=="__main__":
    main()
