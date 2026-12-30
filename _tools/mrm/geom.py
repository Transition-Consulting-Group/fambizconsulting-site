import re, json, numpy as np
N=160
def resample(pts,n,start=None,reverse=False):
    P=np.array(pts,float)
    if reverse: P=P[::-1]
    if start is not None:
        k=int(np.argmin(((P-np.array(start))**2).sum(1))); P=np.roll(P,-k,axis=0)
    Q=np.vstack([P,P[:1]]); seg=np.sqrt(((Q[1:]-Q[:-1])**2).sum(1)); cum=np.concatenate([[0],np.cumsum(seg)])
    t=np.linspace(0,cum[-1],n,endpoint=False)
    x=np.interp(t,cum,Q[:,0]); y=np.interp(t,cum,Q[:,1]); return np.stack([x,y],1)
# swirls from the site's mark
svg=open('/home/claude/fambizconsulting-site/assets/img/tcg-mark.svg').read()
paths=re.findall(r'd="([^"]+)"',svg)
A=[]
for d in paths:
    nums=[float(v) for v in re.findall(r'-?\d+\.?\d*',d)]
    pts=[(960+(nums[i]-32)*5.62, 425+(nums[i+1]-32)*5.62) for i in range(0,len(nums),2)]
    A.append(resample(pts,N))
# ovals: fit ellipses to points read from the film
B0=[(544.8,374.1),(635.6,322.6),(724.6,320.9),(863.3,368.0),(975.3,447.3),(1063.1,550.1),(1117.3,678.8),(1118.1,762.4),(1076.9,839.5),(996.0,880.4),(887.6,878.8),(768.3,835.0),(656.2,755.6),(557.2,634.5),(510.0,489.2)]
B1=[(1090.4,364.9),(1149.1,433.7),(1199.6,525.8),(1219.8,615.5),(1207.6,693.2),(1164.2,750.8),(1094.3,782.1),(1005.2,783.8),(906.5,755.7),(808.5,700.8),(721.8,625.0),(655.5,536.2),(612.5,425.9),(609.3,357.9),(634.3,287.4),(703.1,233.4),(785.6,219.7),(881.7,236.0),(981.2,280.7)]
def fit(pts):
    P=np.array(pts); x,y=P[:,0],P[:,1]
    D=np.stack([x*x,x*y,y*y,x,y,np.ones_like(x)],1); _,_,V=np.linalg.svd(D); a,b,c,d,e,f=V[-1]
    M=np.array([[a,b/2],[b/2,c]]); ctr=np.linalg.solve(2*M,[-d,-e])
    k=-(f+ (a*ctr[0]**2+b*ctr[0]*ctr[1]+c*ctr[1]**2+d*ctr[0]+e*ctr[1]) - (a*ctr[0]**2+b*ctr[0]*ctr[1]+c*ctr[1]**2))
    # value at centre
    fc=a*ctr[0]**2+b*ctr[0]*ctr[1]+c*ctr[1]**2+d*ctr[0]+e*ctr[1]+f
    w,U=np.linalg.eigh(M/(-fc)); ax=1/np.sqrt(w)
    th=np.linspace(0,2*np.pi,2000,endpoint=False)
    pts=ctr+ (np.stack([ax[0]*np.cos(th),ax[1]*np.sin(th)],1)@U.T)
    return ctr,ax,pts
def ov(points,start,second):
    ctr,ax,pts=fit(points)
    # orient like the film: from start towards second
    k=int(np.argmin(((pts-start)**2).sum(1))); nxt=pts[(k+20)%len(pts)]
    rev = np.dot(nxt-pts[k], np.array(second)-np.array(start))<0
    return ctr,ax,resample(pts,N,start=start,reverse=rev)
c0,a0,O0=ov(B0,(544.8,374.1),(554.6,363.5))
c1,a1,O1=ov(B1,(1090.4,364.9),(1106.3,381.4))
mir=lambda P: np.stack([1920-P[:,0],P[:,1]],1)
# film order: F,O,G,M ; G mirrors O (start 1166,657 per film) ; M mirrors F (start 854.6,849.1)
O2=resample(mir(O1)[::-1] if False else mir(O1),N,start=(1166.0,657.4))
O3=resample(mir(O0),N,start=(854.6,849.1))
print('centres',c0,a0,c1,a1)
allp=np.vstack([O0,O1,O2,O3]); print('bbox',allp.min(0),allp.max(0))
r=lambda P:[round(float(v),1) for v in P.flatten()]
json.dump({'A':[r(a) for a in A],'B':[r(O0),r(O1),r(O2),r(O3)]},open('/home/claude/fambizconsulting-site/_tools/mrm/geom.json','w'))
