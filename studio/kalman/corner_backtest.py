"""Does the simulator's simplified band (4 corners: net departures d±7, fertility x0.85/x1.15) hold the real population?
Origins 2008-2021, horizons 5 and 10 years (23 cases), only data known at the origin (d from the filter at that year)."""
import sys; sys.argv=['x','.95','.3','1','1']
import numpy as np, ekf as E
from data import *
E.PHI=.95; E.PR[4]=.3; E.PR[0]=1.; E.ST0=1.
def go(w,fr,src):
    hit=[];miss=[]
    for o in range(2008,2022):
        d=D[o] if src=='filter' else 8.
        r=np.array([E.run(E.x0(*PYR[o],d=max(0,d+s*w),a=a),10) for s in (-1,1) for a in fr])
        for h in (5,10):
            if o+h<=2026:
                y=E.real(o+h); lo,hi=r[:,h].min(),r[:,h].max(); hit.append(lo<=y<=hi)
                if not hit[-1]: miss.append((o,o+h,y,round(lo),round(hi)))
    return sum(hit),len(hit),miss
D={o:E.filt(E.fit(o),y1=o)[0][37] for o in range(2008,2022)}
print({k:round(v,1) for k,v in D.items()})
for w in (5,7,9): print('d±%d'%w,go(w,(.85,1.15),'filter'))
print('fixed 8±7',go(7,(.85,1.15),'fixed'))
