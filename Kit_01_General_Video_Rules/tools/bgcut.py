# Finds a hidden cut in the generated background: small patches of pure background are searched in the next frame (template match, up to 110 px),
# and a frame whose jump differs from its neighbours' motion is listed. Compare with the source's own jump in the same frame.
# usage: python -I bgcut.py NAME SOURCE RESULT OFFSET x0,y0,x1,y1   (background box, px at 1080x1920)
import sys,subprocess,numpy as np,cv2
cv2.setNumThreads(2); n,a,b=sys.argv[1:4]; off=int(sys.argv[4]); X0,Y0,X1,Y1=(int(v)//2 for v in sys.argv[5].split(','))
def rd(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','scale=540:960:flags=area','-f','rawvideo','-pix_fmt','gray','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.uint8).reshape(-1,960,540)
A,B=rd(a)[off:],rd(b); N=min(len(A),len(B)); P=50; R=55
def mv(V,i):
    c=[]
    for y in range(Y0,Y1-P+1,25):
        for x in range(X0,X1-P+1,25):
            t=V[i-1][y:y+P,x:x+P]
            if t.std()<7: continue
            u,v=max(0,x-R),max(0,y-R); m=cv2.matchTemplate(V[i][v:y+P+R,u:x+P+R],t,5); _,s,_,l=cv2.minMaxLoc(m)
            if s>.93: c.append((l[0]+u-x,l[1]+v-y))
    return np.median(c,0)*2 if len(c)>=2 else np.array([np.nan,np.nan])
F=np.array([[0,0]]+[mv(B,i) for i in range(1,N)],float); S=np.array([[0,0]]+[mv(A,i) for i in range(1,N)],float)
def acc(M):
    o=np.zeros(N)
    for i in range(1,N):
        k=[j for j in (i-3,i-2,i-1,i+1,i+2,i+3) if 1<=j<N]; o[i]=np.hypot(*(M[i]-np.nanmedian(M[k],0)))
    return o
f,s=acc(F),acc(S); f0=np.nan_to_num(f); top=np.argsort(-f0)[:5]
print(n,'unreadable frames',int(np.isnan(f).sum()),'| biggest background jumps (frame, flow px, source px):',[(int(i),round(float(f0[i]),1),None if np.isnan(s[i]) else round(float(s[i]),1)) for i in top])
