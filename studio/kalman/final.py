import sys; sys.argv=['x','.95','.3','1','1']
import numpy as np, ekf as E, model as M
from data import *
E.PHI=.95; E.PR[4]=.3; E.PR[0]=1.; E.ST0=1.
h=[]; q=E.fit(2026); x,P,B,ll=E.filt(q,y1=2026,hist=h); sd=np.sqrt(np.diag(P))
print('q',np.round(q,3)); print('2026 pop',x[:36].sum().round(),'C %.0f±%.0f d %.1f±%.1f a %.2f±%.2f mort %.2f±%.2f trend %.2f±%.2f'%tuple(np.ravel([(x[i],sd[i]) for i in (36,37,38,39,40)])))
f=E.flows(x,B); print('flows 2026 births %.1f deaths %.1f out %.1f => %.1f'%(*f,f[0]-f[1]-f[2]))
v=np.array([(z-hh)/s for _,hh,z,s,_ in h]); print('innov std',v.std(0).round(2),'mean',v.mean(0).round(2),'NIS mean',np.mean([a[4] for a in h]).round(2),'(3 expected)')
mae=np.mean(np.abs([(z-hh) for _,hh,z,_,_ in h]),0); print('1-step MAE births,deaths,out',mae.round(1))
mc=E.forecast(x,P,B,q,26,N=4000); site=E.run(E.x0(M.POP0-M.FEM0,M.FEM0),26); site91=E.run(E.x0(*PYR[2026]),26)
for y in (2031,2036,2046,2052): print(y,'median %d 80%% %d-%d'%(np.median(mc[:,y-2026]),*np.percentile(mc[:,y-2026],[10,90])),'site %d'%site[y-2026],'site from 1591 %d'%site91[y-2026])
np.savez('final.npz',mc=mc,site=site)
