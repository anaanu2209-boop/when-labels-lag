"""Host-side numerical checks with NumPy. Run from project root."""
import sys
from pathlib import Path
from itertools import product
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import lab

# Independent, direct regularized regression at each origin, including the warm-up.
y=np.array(lab.COUNTS)/1000
days=np.arange(28,len(y))
phi=2*np.pi*days/365.25
X=np.column_stack([np.ones(len(days)),days/365,np.cos(phi),np.sin(phi),
                   np.isin(days%7,[0,1]),*(y[days-k] for k in [7,14,21,28])])
for lag in (0,2,6):
    actual=lab.predict(lab.COUNTS,lag,'ridge')[28:]
    direct=[]
    for i,row in enumerate(X):
        n=max(i-lag,0)
        gram=np.einsum('ni,nj->ij',X[:n],X[:n])+np.eye(9)
        rhs=np.einsum('ni,n->i',X[:n],y[28:28+n])
        b=np.linalg.solve(gram,rhs)
        assert np.isfinite(b).all()
        direct.append(1000*max(0,np.dot(row,b)))
    error=np.abs(np.array(actual)-direct).max()
    print('Extra delay',lag,'max absolute error',error)
    assert error<1e-6
for project,opt in lab.OPTIONS.items():
    count=0
    for values in product(*opt.values()):
        params=tuple((k,str(v)) for k,v in zip(opt,values))
        result=lab.run(project,params)
        for method in lab.METHODS:
            summary=result['summary'][method]
            arr=np.array([[r['observed'],r[method+'_lo'],r[method+'_hi']] for r in result['rows']])
            obs,lo,hi=arr.T
            hits=(obs>=lo)&(obs<=hi)
            penalty=(np.maximum(lo-obs,0)+np.maximum(obs-hi,0))*200/(100-result['parameters']['target'])
            assert abs(summary['score']-np.mean(hi-lo+penalty))<1e-7
            assert abs(summary['worst']-min(np.convolve(hits,np.ones(28)/28,'valid')))<1e-9
        count+=1
    print(project,count,'control combinations passed')
