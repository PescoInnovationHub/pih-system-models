"""The discrete dynamic system of alpha_hub/static/js/sim_model.js (no Hub: no startups, dam, tourism), step = 1 year.
State x = [m1..m18, f1..f18, C, d, a, q]: men/women per 5-year band, fertile couples, net departures/year,
fertility multiplier, mortality multiplier. B (active businesses) follows its own equation (moves the result by ~1 person)."""
import numpy as np
NB=18
ASFR=np.zeros(NB); ASFR[3:10]=[.002,.015,.045,.075,.055,.013,.001]
QX=np.array([.0006,.0001,.0001,.0003,.0004,.0005,.0006,.0009,.0015,.0025,.004,.007,.011,.017,.028,.045,.075,.095])
# share of the yearly net departures taken from each band. #1162: the measured curve (five-year cohorts 2002-2022 and
# 2006-2026, ages 0-64, migration_by_age.py; negative = returns) replaces the theoretical one, 65+ keeps the theoretical
# values (there the tables measure deaths). On the site it is behind a switch, off: opts.migCurve='measured' in sim_model.js.
MIGW_THEORY=np.array([0,.02,.03,.15,.20,.13,.15,.10,.07,.05,.03,.02,.02,.01,.01,.005,.003,.002]); MIGW_THEORY=MIGW_THEORY/MIGW_THEORY.sum()
MIGW_MEASURED=np.array([.060,-.005,.031,-.048,.075,.068,.419,.243,.180,.080,-.007,-.079,-.047,.01,.01,.005,.003,.002]); MIGW_MEASURED=MIGW_MEASURED/MIGW_MEASURED.sum()
MIGW=MIGW_MEASURED
POP0=np.array([29,45,57,77,70,67,73,78,77,96,125,145,136,130,106,110,64,112.]); FEM0=np.array([15,23,32,34,29,36,38,39,32,47,66,69,71,67,54,60,31,60.])
FS=FEM0/POP0
ALPHA,DELTA,KFERT,PHIC0,SCH=.206,.08,1.552,.551,70
iC,iD,iA,iQ=36,37,38,39; NX=40
def couples(x,B,svc=2.):
    m,f=x[:18],x[18:36]; fm,ff=m[3:10].sum(),f[3:10].sum(); C=x[iC]
    sm,sf=max(0,fm-C),max(0,ff-C)
    rho=np.clip(.42+.03*(svc-2)+.0015*(B*.25-22.5),.15,.95)
    U=ALPHA*rho*2*sm*sf/((sm+sf) if sm+sf>0 else 1)
    return float(np.clip(C+U-DELTA*C,0,.98*min(fm,ff))),ff
def flows(x,B):
    """expected (births, deaths, net departures) of the year"""
    pop=x[:18]+x[18:36]; C1,ff=couples(x,B)
    b=(x[18:36]*ASFR).sum()*KFERT*x[iA]*(C1/ff if ff>0 else 0)
    return np.array([b,x[iQ]*(pop*QX).sum(),x[iD]+(4. if pop[:3].sum()<SCH else 0.)])
def step(x,B,u=None,custb=None):
    """x(k+1)=f(x(k),u); u=(births,deaths,net departures) when observed, else the expected ones"""
    m,f=x[:18],x[18:36]; pop=m+f; e=flows(x,B); b,d,o=e if u is None else u
    C1,_=couples(x,B); qx=np.minimum(.9,QX*(d/(pop*QX).sum()))
    out=np.array(x,float); up_d=np.r_[np.full(17,5.),20.]
    sv,svf=pop*(1-qx),f*(1-qx); up,upf=sv/up_d,svf/up_d
    p,g=sv-up,svf-upf; p[1:]+=up[:-1]; g[1:]+=upf[:-1]; p[-1]+=up[-1]; g[-1]+=upf[-1]
    mv=-o*MIGW; p=np.maximum(0,p+mv); g=np.maximum(0,g+mv*FS); p[0]+=b; g[0]+=b*.487
    out[:18]=p-g; out[18:36]=g; out[iC]=C1
    tot=pop.sum(); work=pop[3:13].sum(); via=min(tot/(custb or tot/120.),work/2.5)
    B1=float(np.clip(B-(max(0,B-via)*.30+B*.02),0,via*1.15))
    return out,B1
def x0(m,f,d=10.,a=1.,q=1.):
    f=np.array(f,float); return np.r_[np.array(m,float),f,PHIC0*f[3:10].sum(),d,a,q]
def run(x,n,B=120.):
    c=x[:36].sum()/B; o=[x[:36].sum()]
    for _ in range(n): x,B=step(x,B,custb=c); o.append(x[:36].sum())
    return np.array(o)
if __name__=='__main__':
    import model as _M
    site={'measured':[1597,1564,1531,1498,1465,1431,1397,1363,1329,1295,1261,1226,1192,1158,1124,1090,1056,1022,989,951,914,877,840,804,768,732,696],
          'theory':[1597,1564,1531,1498,1465,1432,1398,1365,1331,1297,1264,1230,1196,1163,1129,1095,1062,1029,996,963,930,898,861,825,790,754,719]}
    for name,w in (('measured',MIGW_MEASURED),('theory',MIGW_THEORY)):
        _M.MIGW=w; r=_M.run(_M.x0(POP0-FEM0,FEM0),26); print(name,[round(v) for v in r])
        print('max gap with the site (migCurve=%s)'%name,max(abs(round(a)-b) for a,b in zip(r,site[name])))
