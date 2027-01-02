"""مزيكا Epidemic «The New Black» 90 + مؤثرات v3. كل خبطة قوية مشدودة على شبكة الريل (ANCH = فرق الخبطة عن الشبكة بالمللي)."""
import json,os,subprocess,sys,numpy as np
sys.path.insert(0,'scripts'); from edl3 import *
sr=48000; C=json.load(open('work/cues3.json')); N=int(F(END)/30*sr); R2='../ريل 2/work/sfx/'; L='D:/AI/Omar-Workflow-Unified/SFX_Library/'
def rd(p,af='anull',t=170): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-t',str(t),'-af',af,'-ac','2','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
from scipy.signal import resample_poly
BT=BF/30; P=60/89.98; UP=4; m=resample_poly(rd('assets/music/ES_The_New_Black_Mary_Riddle.mp3',t=180),UP,1,axis=0).astype(np.float32)
ANCH={179:-6,181:-3,184:-2,185:4,191:4,193:11,195:0,197:-10,199:-20,200:-29,202:-38,205:-41,209:-46, 165:-10,167:0,169:-2,172:-16,174:-12,177:2, 249:0,253:-10,261:-10}
M=np.zeros((N,2),np.float32); tt=np.arange(N)/sr/BT; x=.03                                              # ضربة الريل لكل عينة
for k,(r0,s0) in enumerate(SONG):
    r1=SONG[k+1][0] if k+1<len(SONG) else END+1; A=sorted(q for q in ANCH if s0<=q<=s0+r1-r0); q=(tt>=r0-(x if k else 0))&(tt<r1+x); b=tt[q]-r0+s0
    pos=(b*P+np.interp(b,A,[ANCH[z]/1000 for z in A]))*sr*UP; i=np.clip(pos.astype(int),0,len(m)-2); w=(pos-i)[:,None].astype(np.float32); y=m[i]*(1-w)+m[i+1]*w
    g=np.ones(len(b)); g=np.minimum(g,np.clip((tt[q]-r0+x)/(2*x),0,1)) if k else g; g=np.minimum(g,np.clip((r1+x-tt[q])/(2*x),0,1)) if k+1<len(SONG) else g; M[q]+=y*np.sin(g*np.pi/2)[:,None].astype(np.float32)
M*=np.interp(tt,[0,HIT-.1,HIT,STOP,STOP+.3,NEW,OUTRO,END],[.8,.8,.74,.74,1.05,1.,.9,.9])[:,None].astype(np.float32)
if '--music' in sys.argv: np.save(sys.argv[1],M); sys.exit()
fx=np.zeros((N,2),np.float32); db=lambda v:10**(v/20)
def put(s,b,gn,pan=0,peak=False):
    i=int(b*BT*sr)-(int(np.argmax(np.abs(s).max(1))) if peak else 0); a=max(0,-i); i=max(0,i); s=s[a:a+N-i]*gn; fx[i:i+len(s)]+=s*np.float32([1-max(0,pan),1+min(0,pan)])
cut=lambda s,d:s[:int(d*sr)]*np.linspace(1,0,min(len(s),int(d*sr)))[:,None]
boom,low=rd(R2+'boom.wav'),rd(R2+'low.wav'); wh,sw=rd(L+'base_whoosh_fast.wav'),rd(L+'base_swoosh_smooth.wav'); mk=cut(rd(L+'base_marker_strike.wav'),.25); pp=cut(rd(L+'base_paper_slide.wav'),.3); ck=rd(L+'base_click_ui.wav')
put(boom,0,db(-9)); put(wh,HIT-.12,db(-7),peak=True)
for b,v in((HIT,-4),(12,-9),(18,-9),(24,-9),(NEW,-5)): put(boom,b,db(v)); put(low,b,db(v+2))
rng=np.random.default_rng(3)
for f in C['switch']: put(pp if rng.random()<.5 else mk,f/BF,db(-15+rng.uniform(-2,1.5)),rng.uniform(-.6,.6))
big={F(b) for b in START}
for q,f in enumerate(C['cuts']):
    if f not in big: put(cut(boom,.3),f/BF,db(-12 if q%2 else -10)); put(mk,f/BF,db(-10))
for a,e in C['long']: put(wh,a/BF+.06,db(-12),peak=True); put(sw,e/BF-.06,db(-11),peak=True)      # دخول وخروج السبيد رامب
put(cut(boom,.5),STOP,db(-9)); put(sw,FLIP+.23,db(-9),peak=True); put(ck,FLIP+.45,db(2)); put(wh,NEW-.07,db(-10),peak=True)
# الشرارة: دفعات لحام حقيقية (Epidemic) بتقرب من بعض لحد الولعة، وبعدها ولعة + لمبة بتنوّر وأزيز خفيف
A='assets/sfx/ES_'; nz=lambda z:z/(np.abs(z).max()+1e-6); W0=rd(A+'Welding_Short_Impulses_01.mp3'); B0=[W0[int(a*sr):int((a+.42)*sr)] for a in(1.38,0.05,3.05,4.38,5.95,7.6,9.05,10.7,13.45,15.05)]
b=OUTRO+1; q=0
while b<LIT-.05: u=(b-OUTRO-1)/3; put(cut(nz(B0[q%10]),.3),b,db(-11+6*u),rng.uniform(-.25,.25)); b+=.24-.13*u; q+=1
fi=nz(rd(A+'Fire_Ignite_Sparkles_Tail_02.mp3')); put(fi[int(np.argmax(np.abs(fi).max(1)>.35)):],LIT,db(-4)); fl=nz(rd(A+'Fluorescent_Power_Up_05.mp3')[int(.45*sr):int(3.4*sr)]); put(cut(fl,2.9),LIT,db(-7))
put(boom,LIT,db(-3)); put(low,LIT,db(-1)); put(sw,OUTRO+.5,db(-11),peak=True); put(sw,FLY+.6,db(-9),peak=True); put(cut(boom,.6),FLY+1.25,db(-13))
y=M+fx; d=int(1.3*sr); y[-d:]*=(np.cos(np.linspace(0,np.pi,d))*.5+.5)[:,None]
p='work/v2/mix3.f32'; open(p,'wb').write(y.astype(np.float32).tobytes()); I=['ffmpeg','-hide_banner','-nostats','-y','-f','f32le','-ar','48000','-ac','2','-i',p]
lim=lambda g:f'volume={g:.2f}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=2:release=60,aresample=48000'; G=0.
for _q in range(4):                                                                                   # لاودنس ثابت من غير ما الهدوء يتنفخ
    e=subprocess.run(I+['-af',lim(G)+',ebur128=peak=true','-f','null','-'],capture_output=True,text=True,encoding='utf8',errors='ignore').stderr; G+=-14-float(e.split('I:')[-1].split('LUFS')[0])
subprocess.run(I[:1]+['-v','error']+I[2:]+['-af',lim(G),sys.argv[1]],check=True); os.remove(p); print('mix ok',N/sr,'gain',round(G,1))
