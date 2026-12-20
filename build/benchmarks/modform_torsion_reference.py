"""Independent level-30 verification after PARI stack exhaustion."""
import json
from pathlib import Path
from time import perf_counter
from sage.all import Gamma0, ModularForms, QQ, ZZ, GF, PolynomialRing, matrix, lcm
import sage.modular.modform
sage.modular.modform.__path__.insert(0,str(Path(__file__).resolve().parents[2]/"src/sage/modular/modform"))
from sage.modular.modform.torsion_basis import torsion_basis

n,k=30,48
G=Gamma0(n); P=int(G.index())*k//12+1
D=int(G.dimension_modular_forms(k))
t=perf_counter()
R=PolynomialRing(ZZ,"q")
gens=[]
for f in ModularForms(n,2).q_expansion_basis(P):
    row=f.padded_list(P)
    c=lcm([x.denominator() for x in row])
    gens.append(R([c*x for x in row]))
rows=[R.one()]
for w in range(2,k+1,2):
    target=int(G.dimension_modular_forms(w))
    kept=[]
    for g in gens:
        cand=kept+[(g*f).truncate(P) for f in rows]
        A=matrix(GF(65521),[[f[j] for j in range(P)] for f in cand])
        piv=A.transpose().pivots()
        kept=[cand[i] for i in piv]
        if len(kept)==target: break
    assert len(kept)==target,(w,len(kept),target)
    rows=kept
A=matrix(QQ,[[f[j] for j in range(P)] for f in rows]).echelon_form()
elapsed=perf_counter()-t
F=torsion_basis(ModularForms(n,k),P,prime=10007,fallback=False)
B=matrix(QQ,[f.padded_list(P) for f in F]).echelon_form()
assert len(A.pivots())==D and A==B
print(json.dumps(dict(record="independent_reference",N=n,k=k,P=P,dim=D,
                      seconds=elapsed,equal=True)))
