"""Extended Kalman filter on model.py. Each year k: (1) flows z=[births,deaths,net departures] correct [C,d,a,q];
(2) x(k+1)=f(x(k),u=z) (flows known: no double use); (3) the ISTAT pyramid at 1 January corrects the 36 bands."""
import numpy as np, sys
from scipy.optimize import minimize
from data import *; from model import *
import model as M
iT=40; NX=41; M.NX=41
PHI=.9
PR=[1.,.04,.04,1.,.3]; ST0=1.
def jac(fn,x,eps):
    f0=fn(x); J=np.zeros((len(f0),NX))
    for i in range(NX):
        h=eps[i]; xp=x.copy(); xm=x.copy(); xp[i]+=h; xm[i]-=h; J[:,i]=(fn(xp)-fn(xm))/(2*h)
    return f0,J
EPS=np.r_[np.full(36,.05),.05,.05,.005,.005,.05]
def adv(s,B,u,cu):
    out,b=step(s,B,u,cu); out[iD]=s[iD]+s[iT]; out[iT]=PHI*s[iT]; return out,b
def filt(q,y0=2002,y1=2026,hist=None):
    """q=(sd/yr of d, of a, of q, factor of the noise of net departures). Uses flows of years < y1, pyramids <= y1."""
    sd,sa,sq,g,st=q; m,f=PYR[y0]; x=np.r_[x0(m,f,0.,1.,1.),0.]; P=np.diag(np.r_[np.full(36,1.),(.15*x[iC])**2,10.**2,.35**2,.25**2,ST0**2]); B=120.; ll=0; cu=x[:36].sum()/B
    for y in range(y0,y1):
        u=None
        if y in BIRTHS:
            i,o=MOVES[y]; z=np.array([BIRTHS[y],DEATHS[y],o-i],float)
            h,H=jac(lambda s:flows(s,B),x,EPS); R=np.diag([max(h[0],3),max(h[1],5),g*60.])
            S=H@P@H.T+R; K=P@H.T@np.linalg.inv(S); v=z-h; ll+=-.5*(v@np.linalg.solve(S,v)+np.linalg.slogdet(2*np.pi*S)[1])
            if hist is not None: hist.append((y,h.copy(),z,np.sqrt(np.diag(S)),v@np.linalg.solve(S,v)))
            x=x+K@v; P=(np.eye(NX)-K@H)@P@(np.eye(NX)-K@H).T+K@R@K.T; u=z
        pop=x[:18]+x[18:36]; f0,F=jac(lambda s:adv(s,B,u,cu)[0],x,EPS); _,B=adv(x,B,u,cu)
        qn=(pop*QX+60*np.abs(MIGW)*.5+.05*pop)/2
        Q=np.diag(np.r_[qn,qn,(.04*x[iC])**2,sd**2,sa**2,sq**2,st**2]); x=f0; P=F@P@F.T+Q
        if y+1 in PYR and y+1<=y1:
            zz=np.r_[PYR[y+1][0],PYR[y+1][1]].astype(float); H=np.eye(36,NX); S=P[:36,:36]+np.eye(36)*.02; K=P[:,:36]@np.linalg.inv(S)
            x=x+K@(zz-x[:36]); P=(np.eye(NX)-K@H)@P@(np.eye(NX)-K@H).T+.02*K@K.T
        P=(P+P.T)/2
    return x,P,B,ll
def fit(y1):
    f=lambda l:-(filt(np.exp(l),y1=y1)[3]-.5*np.sum(((l-np.log(PR))/np.array([.7,.7,.7,.4,.7]))**2))
    r=minimize(f,np.log(PR),method='Nelder-Mead',options=dict(maxiter=220,xatol=.03,fatol=.02)); return np.exp(r.x)
def forecast(x,P,B,q,n,N=1500,seed=1):
    rng=np.random.default_rng(seed); L=np.linalg.cholesky(P+1e-9*np.eye(NX)); out=np.zeros((N,n+1)); sd,sa,sq,g,st=q
    for i in range(N):
        s=x+L@rng.standard_normal(NX); s[:36]=np.maximum(0,s[:36]); s[iA]=max(.2,s[iA]); s[iQ]=max(.4,s[iQ]); b=B; c=s[:36].sum()/B; out[i,0]=s[:36].sum()
        for k in range(1,n+1):
            e=flows(s,b); u=(rng.poisson(max(e[0],0)),rng.poisson(max(e[1],0)),e[2]+rng.normal(0,np.sqrt(60*g)))
            s,b=adv(s,b,u,c); s[iD]+=rng.normal(0,sd); s[iT]+=rng.normal(0,st); s[iA]=max(.2,s[iA]+rng.normal(0,sa)); s[iQ]=max(.4,s[iQ]+rng.normal(0,sq)); out[i,k]=s[:36].sum()
    return out
def runt(x,n,B):
    c=x[:36].sum()/B; o=[x[:36].sum()]
    for _ in range(n): x,B=adv(x,B,None,c); o.append(x[:36].sum())
    return np.array(o)
real=lambda y:sum(PYR[y][0])+sum(PYR[y][1])
if __name__=='__main__':
    PHI=float(sys.argv[1]); PR[4]=float(sys.argv[2]); PR[0]=float(sys.argv[3]); ST0=float(sys.argv[4])
    hits=tot=0; E={5:[],10:[]}; E0={5:[],10:[]}
    for o in range(2008,2022):
        q=fit(o); x,P,B,_=filt(q,y1=o); n=2026-o; mc=forecast(x,P,B,q,n,N=300); pt=runt(x,n,B); base=run(x0(*PYR[o]),n)
        for h in (5,10):
            if h<=n:
                E[h].append(100*(pt[h]/real(o+h)-1)); E0[h].append(100*(base[h]/real(o+h)-1)); lo,hi=np.percentile(mc[:,h],[10,90]); hits+=lo<=real(o+h)<=hi; tot+=1
        print(o,'t %.2f'%x[iT],'d %.1f a %.2f q %.2f'%tuple(x[37:40]),'2026: %d (%.1f%%) site-params %d (%.1f%%)'%(pt[n],100*(pt[n]/1591-1),base[n],100*(base[n]/1591-1)),flush=True)
    for h in (5,10): print('h',h,'n',len(E[h]),'MAPE EKF %.1f max %.1f bias %.1f | fixed (hindsight) %.1f max %.1f bias %.1f'%(np.mean(np.abs(E[h])),np.max(np.abs(E[h])),np.mean(E[h]),np.mean(np.abs(E0[h])),np.max(np.abs(E0[h])),np.mean(E0[h])))
    print('coverage 80%%: %d/%d'%(hits,tot))
