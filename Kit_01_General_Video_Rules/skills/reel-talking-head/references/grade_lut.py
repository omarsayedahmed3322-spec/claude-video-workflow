# One clean grade, straight from the ungraded master: lightness curve in Lab (hue untouched), small white balance,
# slight yellow reduction in the skin hue range only. Same LUT for the whole frame, no stacked RGB curves.
# usage: python -I grade_lut.py OUT.cube VARIANT
import numpy as np, cv2, sys
V={ # curve (L in->out), wb da,db at white, skin: hue shift deg, chroma gain ; global chroma
 'A':dict(c=[(0,0),(10,9),(30,30.5),(61,64.5),(80,84),(100,100)],da=0.2,db=2.0,hs=-2,sc=.95,gc=1.0),
 'B':dict(c=[(0,0),(10,8.5),(30,30.5),(61,66.5),(80,86),(100,100)],da=0.2,db=2.4,hs=-4,sc=.90,gc=1.0),
 'C':dict(c=[(0,0),(10,8),(30,31),(61,68.5),(80,87.5),(100,100)],da=0.2,db=2.8,hs=-6,sc=.84,gc=1.02)}
def pchip(xs,ys,x):
    xs=np.array(xs,float); ys=np.array(ys,float); h=np.diff(xs); d=np.diff(ys)/h; m=np.zeros(len(xs))
    for i in range(1,len(xs)-1):
        if d[i-1]*d[i]>0:
            w1=2*h[i]+h[i-1]; w2=h[i]+2*h[i-1]; m[i]=(w1+w2)/(w1/d[i-1]+w2/d[i])
    m[0]=d[0]; m[-1]=d[-1]; k=np.clip(np.searchsorted(xs,x,side='right')-1,0,len(h)-1); t=(x-xs[k])/h[k]
    return (2*t**3-3*t**2+1)*ys[k]+(t**3-2*t**2+t)*h[k]*m[k]+(-2*t**3+3*t**2)*ys[k+1]+(t**3-t**2)*h[k]*m[k+1]
def apply(bgr01,v):
    p=V[v]; lab=cv2.cvtColor(bgr01.astype(np.float32),cv2.COLOR_BGR2LAB); L,a,b=[lab[...,i].astype(float) for i in range(3)]
    C0=np.hypot(a,b); n=np.clip(L/80,0,1)*np.exp(-(C0/22)**2)      # white balance acts on near-neutrals, fades on colours
    a=a+p['da']*n; b=b+p['db']*n
    C=np.hypot(a,b); H=np.degrees(np.arctan2(b,a))
    w=np.exp(-((H-60)/22)**2)*np.clip((C-10)/12,0,1)*np.clip((L-25)/20,0,1)   # skin/orange range
    H=H+p['hs']*w; C=C*p['gc']*(1-(1-p['sc'])*w); L2=pchip(*zip(*p['c']),L)
    r=np.radians(H); out=np.dstack([L2,C*np.cos(r),C*np.sin(r)]).astype(np.float32)
    return np.clip(cv2.cvtColor(out,cv2.COLOR_LAB2BGR),0,1)
if __name__=='__main__':
    N=49; g=np.linspace(0,1,N); B,G,R=np.meshgrid(g,g,g,indexing='ij')
    o=apply(np.dstack([B.ravel()[None],G.ravel()[None],R.ravel()[None]]),sys.argv[2])[0]
    with open(sys.argv[1],'w') as f:
        f.write(f'LUT_3D_SIZE {N}\n'); [f.write('%.6f %.6f %.6f\n'%(p[2],p[1],p[0])) for p in o]
