"""camera speed per frame (log growth of the photo wall), smoothed over a cluster of points; prints peaks"""
import cv2,numpy as np,sys
def curve(p):
    c=cv2.VideoCapture(p);G=[]
    while 1:
        k,f=c.read()
        if not k:break
        G.append(cv2.cvtColor(cv2.resize(f,(720,1280),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
    m=np.zeros_like(G[0]);m[:400]=255;v=[0]
    for a,b in zip(G,G[1:]):
        q=cv2.goodFeaturesToTrack(a,900,.005,5,mask=m);r,st,_=cv2.calcOpticalFlowPyrLK(a,b,q,None,winSize=(21,21),maxLevel=4);ok=st[:,0]==1;P=q[ok][:,0];Q=r[ok][:,0]
        # median pairwise log-scale of neighbouring points: independent of which photo they sit on
        i=np.random.default_rng(0).integers(0,len(P),(6000,2));d0=np.linalg.norm(P[i[:,0]]-P[i[:,1]],axis=1);d1=np.linalg.norm(Q[i[:,0]]-Q[i[:,1]],axis=1);s=(d0>25)&(d0<260)&(d1>1);v.append(float(np.median(np.log(d1[s]/d0[s]))))
    return np.array(v)
if __name__=='__main__':
    for p in sys.argv[1:]:
        v=curve(p)*1000;n=len(v);print(p.split('/')[-1]);print(' '.join(f'{x:.0f}' for x in v[24:]))
        pk=[i for i in range(30,n-3) if v[i]==v[i-5:i+6].max() and v[i]>1.35*np.median(v[max(24,i-12):i+13])];print(' peaks',pk,'gaps',np.diff(pk))
