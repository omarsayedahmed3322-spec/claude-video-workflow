"""Slow motion without optical flow (flow tears repeated pleats): one homography per pair of frames (ECC), warp both neighbours to the in-between moment, blend.
usage: python slow_clip.py SRC START DUR FRAMES_OUT WIDTH OUT.mp4"""
import cv2,numpy as np,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
src,ss,du,n,W,out=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]; cv2.setNumThreads(1)
w,h=[int(x) for x in subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=width,height','-of','csv=p=0:s=x',src]).decode().strip().strip('x').split('x')[:2]]
raw=subprocess.run(['ffmpeg','-v','error','-ss',str(ss),'-t',str(du),'-i',src,'-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
if subprocess.run(['ffmpeg','-v','error','-i',src,'-frames:v','1','-f','image2pipe','-c:v','png','-'],capture_output=True).stdout[16:24]!=w.to_bytes(4,'big')+h.to_bytes(4,'big'): w,h=h,w      # rotated phone clip
F=np.frombuffer(raw,np.uint8).reshape(-1,h,w,3); H=round(W*h/w/2)*2; print(len(F),'source frames',w,h,'->',n,'at',W,H)
g=[cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),1.2) for f in F]
def ecc(i):
    M=np.eye(3,dtype=np.float32)
    try: c,M=cv2.findTransformECC(g[i],g[i+1],M,cv2.MOTION_HOMOGRAPHY,(3,200,1e-6),None,5); return c,M.astype(float)
    except cv2.error: return 0,np.eye(3)
with ThreadPoolExecutor(6) as e: R=list(e.map(ecc,range(len(F)-1)))
print('ECC min %.4f mean %.4f'%(min(c for c,_ in R),np.mean([c for c,_ in R])))
S=np.diag([W/w,H/h,1.]); Si=np.linalg.inv(S)
def fr(k):
    x=k*(len(F)-1)/(n-1); i=min(int(x),len(F)-2); a=x-i; M=R[i][1]/R[i][1][2,2]; I=np.eye(3)
    # M maps a point of frame i to frame i+1. In-between view a: p_i -> p_a = (1-a)p + a*M(p) ~ Ga
    Ga=I+(M-I)*a; toi=np.linalg.inv(Ga); toj=M@toi
    p=cv2.warpPerspective(F[i],S@Ga@Si@np.diag([W/w,H/h,1.]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); q=cv2.warpPerspective(F[i+1],S@np.linalg.inv(toj)@Si@np.diag([W/w,H/h,1.]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(p,1-a,q,a,0)
p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','unsharp=5:5:0.35','-c:v','h264_nvenc','-qp','13','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
with ThreadPoolExecutor(6) as e:
    for f in e.map(fr,range(n)): p.stdin.write(f.tobytes())
p.stdin.close(); assert p.wait()==0
