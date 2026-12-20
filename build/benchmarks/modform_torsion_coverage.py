"""PARI comparison and exact Eisenstein-generator coverage survey."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from time import perf_counter

def setup():
    import sage.modular.modform
    sage.modular.modform.__path__.insert(0,str(Path(__file__).resolve().parents[2]/"src/sage/modular/modform"))

def worker(n,k,extra,backend,prime,path):
    from sage.all import Gamma0, ModularForms, QQ, matrix
    from sage.libs.pari import pari
    from sage.version import version
    setup()
    from sage.modular.modform.torsion_basis import torsion_basis
    P=max(extra,int(Gamma0(n).index())*k//12+1)
    D=int(Gamma0(n).dimension_modular_forms(k))
    M=ModularForms(n,k)
    if backend=="pari":
        pari.allocatemem(512<<20,silent=True)
    t=perf_counter()
    if backend=="torsion":
        F=torsion_basis(M,P,prime=prime,fallback=False)
        rows=[[f[j] for j in range(P)] for f in F]
    else:
        F=pari.mfcoefs(pari.mfinit([n,k],4),P-1)
        rows=[[QQ(f[j]) for j in range(P)] for f in F]
    elapsed=perf_counter()-t
    assert len(rows)==D
    print(json.dumps(dict(record="timing",N=n,k=k,P=P,dim=D,backend=backend,
                          seconds=elapsed,prime=prime,sage=version)),flush=True)
    A=matrix(QQ,rows).echelon_form()
    assert len(A.pivots())==D
    Path(path).write_text("\n".join(",".join(str(x) for x in row) for row in A.rows()))
    print(json.dumps(dict(record="checked",N=n,k=k,P=P,dim=D,backend=backend,
                          seconds=elapsed,prime=prime)),flush=True)

def bench(n,k,extra,prime,timeout):
    with tempfile.TemporaryDirectory() as tmp:
        ok={}
        for backend in ("torsion","pari"):
            file=Path(tmp)/backend
            cmd=[sys.executable,__file__,"worker",str(n),str(k),str(extra),str(prime),backend,str(file)]
            try:
                r=subprocess.run(cmd,capture_output=True,text=True,timeout=timeout)
                print(r.stdout,end="",flush=True)
                if r.returncode or not file.exists():
                    print(json.dumps(dict(record="error",N=n,k=k,P=extra,backend=backend,error=r.stderr[-2000:])),flush=True)
                else:
                    ok[backend]=file
            except subprocess.TimeoutExpired as e:
                print(json.dumps(dict(record="timeout",N=n,k=k,P=extra,backend=backend,
                   timeout=timeout,partial=(e.stdout or b"").decode(errors="replace") if isinstance(e.stdout,bytes) else e.stdout)),flush=True)
        equal=ok["torsion"].read_bytes()==ok["pari"].read_bytes() if len(ok)==2 else None
        print(json.dumps(dict(record="comparison",N=n,k=k,P=extra,equal=equal)),flush=True)
        if equal is False:
            raise SystemExit("exact basis mismatch")

def survey(n,Kmax):
    from sage.all import Gamma0, ZZ, QQ, GF, PolynomialRing, matrix, divisors
    G=Gamma0(n); idx=int(G.index()); P=Kmax*idx//12+1
    R=PolynomialRing(ZZ,"q")
    # Independent generator expansions from divisor sums, no torsion sampling.
    gens=[]
    for w in (2,4,6):
        a=[0]*P
        for d in range(1,P):
            v=d**(w-1)
            for j in range(d,P,d):
                a[j]+=v
        for d in divisors(n):
            d=int(d)
            if w==2 and d==1:
                continue
            b=[0]*P
            for j in range(1,P):
                if w==2:
                    b[j]=24*a[j]-(24*d*a[j//d] if j%d==0 else 0)
                elif j%d==0:
                    b[j]=(240 if w==4 else -504)*a[j//d]
            b[0]=d-1 if w==2 else 1
            gens.append((w,R(b)))
    spaces={0:[R.one()]}
    for k in range(2,Kmax+1,2):
        t=perf_counter()
        D=int(G.dimension_modular_forms(k))
        B=k*idx//12+1
        kept=[]
        for w,g in gens:
            if w>k: continue
            cand=kept+[(g*f).truncate(P) for f in spaces[k-w]]
            if not cand: continue
            # A full rank modulo a prime certifies a full rational span.
            A=matrix(GF(65521),[[f[j] for j in range(B)] for f in cand])
            piv=A.transpose().pivots()
            if len(piv)!=D:
                # Exact rank is necessary to distinguish a genuine deficit
                # from bad reduction; preserve the exact graded span.
                A=matrix(QQ,[[f[j] for j in range(B)] for f in cand])
                piv=A.transpose().pivots()
            kept=[cand[i] for i in piv]
            if len(kept)==D: break
        spaces[k]=kept
        print(json.dumps(dict(record="survey",N=n,k=k,P=B,dim=D,rank=len(kept),
                         full=len(kept)==D,seconds=perf_counter()-t)),flush=True)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("mode",choices=["bench","survey","worker"]);p.add_argument("N",type=int)
    p.add_argument("k",type=int);p.add_argument("extra",type=int,nargs="?",default=0)
    p.add_argument("prime",type=int,nargs="?",default=10007)
    p.add_argument("backend",nargs="?");p.add_argument("path",nargs="?")
    p.add_argument("--timeout",type=int,default=120)
    a=p.parse_args()
    if a.mode=="worker": worker(a.N,a.k,a.extra,a.backend,a.prime,a.path)
    elif a.mode=="bench": bench(a.N,a.k,a.extra,a.prime,a.timeout)
    else: survey(a.N,a.k)
