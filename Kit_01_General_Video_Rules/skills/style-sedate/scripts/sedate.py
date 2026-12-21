from pathlib import Path
import os, math, json, base64, subprocess as sp
from functools import lru_cache
from contextlib import contextmanager
import cv2 as cv, numpy as np, soundfile as sf, pyloudnorm as py
from scipy.signal import butter,sosfilt,resample_poly
from scipy.ndimage import maximum_filter1d,gaussian_filter1d
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
ASSETS=Path(os.getenv('SEDATE_HOME','D:/Montage-02/Master-Editing-Library/style-sedate'))/'assets'
PRESETS=json.loads((HERE/'presets.json').read_text('utf-8-sig'))
S=48000
W,H=1080,1920
m=py.Meter(S)
cv.setNumThreads(2)
def db(x):return 10**(x/20)
def norm(x,level):return x*db(level-m.integrated_loudness(x))
@lru_cache(None)
def sound(p):
 return np.frombuffer(sp.check_output(['ffmpeg','-loglevel','fatal','-i',str(ASSETS/'SFX'/p),'-t','6','-ar','48000','-ac','2','-f','f32le','-']),np.float32).reshape(-1,2).astype(float)
def cue(f,p,l,pre=.1,post=.25,rate=1.,pan=0,band=(70,14000),offset=0,attack=None):
 x=sound(p)[int(offset*S):int((offset+3)*S)]
 if rate!=1:x=resample_poly(x,100,round(rate*100),axis=0)
 x=sosfilt(butter(2,band,fs=S,btype='band',output='sos'),x,axis=0)
 pk=np.argmax(np.convolve(np.abs(x).mean(axis=1),np.ones(144),'same')) if attack is None else round(attack*S)
 mid=round(f*1600)
 lo=max(mid-pk,mid-round(S*pre),0);hi=min(mid+len(x)-pk,mid+round(S*post),N)
 if hi<=lo:raise ValueError((p,f,'cue outside timeline'))
 a=x[pk+lo-mid:pk+hi-mid].copy()
 a*=np.interp(np.arange(lo,hi),[lo,min(mid,lo+int(pre*S*.78)),mid+int((hi-mid)*.18),hi-1],[0,1,1,0])[:,None]
 a*=np.array([1-pan,1+pan])
 if np.max(np.abs(a))<1e-7:raise ValueError(p)
 fx[lo:hi]+=a*db(l)/np.max(np.abs(a))
 notes.append(dict(frame=f,source=str(p),peak=l,start=lo,stop=hi,rate=rate,pan=pan))

def data(path):return 'data:font/ttf;base64,'+base64.b64encode(path.read_bytes()).decode()
def circ(t):return math.sqrt(1-(1-np.clip(t,0.,1.))**2)

shape=(H,W,3)
def fade(stops):
 return np.interp(np.arange(H),list(stops)[::2],list(stops)[1::2]).astype('f')[:,None,None]
grad=1-fade([920,0,960,.016,1040,.024,1120,.055,1200,.118,1280,.2,1360,.31,1440,.44,1480,.5,1560,.64,1600,.71,1720,.86,1840,.96,1919,.98])
def pan(a,w,h,z,cx,cy):
 z=max(z,w/a.shape[1],h/a.shape[0])
 iw,ih=a.shape[1],a.shape[0]
 return cv.warpAffine(a,np.array([[z,0,min(0,max(w-iw*z,w/2-cx*z))],[0,z,min(0,max(h-ih*z,h/2-cy*z))]]),(w,h),flags=cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
def grade(a,levels):
 return cv.multiply(a, np.broadcast_to(levels,a.shape),dtype=cv.CV_8U)
wide=fade([0,.94,340,1.,900,1,970,.76,1090,.48,1220,.53,1300,.80,1380,1.,1690,1.,1850,.79,1920,.61])
mid=fade([0,.95,330,1,870,1.,970,.68,1050,.51,1200,.45,1320,.63,1520,.72,1750,.4,1920,.18])
base=fade([0,.94,340,1,1690,1,1850,.79,1920,.61])
scan=np.round(3.15*np.cos(2*np.pi*(np.arange(H)+.04)/5.294)).astype(np.int16)[:,None,None]
def apply(a,ov,y0=0):
 y,rgb,alpha=ov;y+=y0
 h=min(len(alpha),a.shape[0]-y)
 if h<=0:return
 a[y:y+h]=a[y:y+h]*alpha[:h]+rgb[:h]
def roundcopy(dst,img,x,y,r):
 h,w=img.shape[:2];y=int(y);x=int(x)
 top=max(0,-y);bt=min(h,H-y);l=max(0,-x);rt=min(w,W-x)
 if top>=bt or l>=rt:return
 dest=dst[y+top:y+bt,x+l:x+rt]
 if r==0:dest[:]=img[top:bt,l:rt];return
 mask=np.full((h,w),255,'uint8')
 for i,j in [(0,0),(0,h-r),(w-r,0),(w-r,h-r)]:
  cut=mask[j:j+r,i:i+r];cut[:]=0;cv.circle(cut,(r if i==0 else 0,r if j==0 else 0),r,255,-1,cv.LINE_AA)
 cv.copyTo(img[top:bt,l:rt],mask[top:bt,l:rt],dest)
def intro(f,b,cx,cy,zoom,turn,hitframe,net=None):
   clean=False
   z=zoom*(1+.15*(1-circ(f/31)))
   m=np.array([[z,0,540-(cx+25-25*circ((f-40)/28))*z],[0,z,960-cy*z]])
   if f>=turn:
    ease=(1-math.cos(math.pi*float(np.clip((f-turn)/max(1,hitframe-turn-4),0,1))))*.5
    hit=[0,.04,.22,.70,1,.96,.91,.88,.86,.85][max(0,min(9,f-hitframe+4))]
    z=zoom*(2.92-.25*ease+.54*hit)/2.92
    m=np.array([[z,0,540-(cx-16*ease)*z],[0,z,960-(cy-22*ease)*z]])
   a=pan(b,W,H,z,(540-m[0,2])/z,(960-m[1,2])/z) if z<1.2 or not (W-W*z<=m[0,2]<=0 and H-H*z<=m[1,2]<=0) else cv.warpAffine(b,m,(W,H),flags=cv.INTER_CUBIC)
   a=cv.addWeighted(a,1.39,cv.GaussianBlur(a,(0,0),2.1),-.39,0)
   a=a.astype('f')
   if net is not None and f in [1,3,5]:
    inp=(cv.resize(a,(320,320))[:,:,::-1]/255.-np.array([.485,.456,.406]))/np.array([.229,.224,.225])
    u=net.run(None,{net.get_inputs()[0].name:inp.transpose(2,0,1)[None].astype('f')})[0][0,0]
    u=(u-u.min())/(u.max()-u.min()+1e-8)
    alpha=np.maximum(u,cv.GaussianBlur(cv.dilate(u,np.ones((9,13),'uint8')),(0,0),5+f*.75))
    alpha=cv.resize(alpha,(W,H))[:,:,None]
    a=a*(1-alpha)+255*alpha
   a*=grad if clean else grad*fade([0,1,801,1,902,.79,967,.53,1045,.55,1130,.69,1370,.93,1500,1])
   if f>=turn:
    if not clean:a*=fade([0,1,810,1,975,.89,1090,.49,1250,.43,1460,.89,1920,1])
    flash={-1:.37,0:.13,1:.025}.get(f-hitframe,0)
    a+=flash*(255-a)
   return np.clip(a,0,255).astype('uint8')

def color(hexcode):
 return tuple(bytes.fromhex(hexcode.lstrip('#'))[::-1])

@contextmanager
def graphics(brand):
 for key in ('primary','accent','ink','secondary','soft','surface','alert','tone'):
  if len(color(brand[key]))!=3:raise ValueError(key)
 fonts={'text':Path(brand.get('regular',ASSETS/'fonts/IBMPlexSansArabic-Regular.ttf')),
        'strong':Path(brand.get('bold',ASSETS/'fonts/IBMPlexSansArabic-Bold.ttf'))}
 with sync_playwright() as pw:
  exe=os.getenv('SEDATE_CHROME') or next((Path.home()/'.cache/hyperframes/chrome').rglob('chrome-headless-shell.exe'),None)
  browser=pw.chromium.launch(executable_path=str(exe) if exe else None,headless=True,args=['--disable-gpu'])
  p=browser.new_page()
  p.set_content('<style>'+''.join('@font-face{font-family:'+k+';src:url("'+data(path)+'")}' for k,path in fonts.items())+'</style><canvas width=1080 height=1920></canvas>')
  p.evaluate('b=>{window.brand=b}',brand)
  p.add_script_tag(content=(HERE/'type.js').read_text('utf-8-sig'))
  p.evaluate("""async()=>{for(const k of ['text','strong']){
    const faces=await document.fonts.load('60px '+k,'العربية')
    if(faces.length!==1||faces[0].status!=='loaded')throw Error(k)
  }await document.fonts.ready}""")
  def draw(f,rows):
   y,png=p.evaluate('a=>paint(...a)',[f,rows])
   rgba=cv.imdecode(np.frombuffer(base64.b64decode(png),np.uint8),cv.IMREAD_UNCHANGED)
   alpha=rgba[:,:,3:4].astype('f')/255
   return y,rgba[:,:,:3]*alpha,1-alpha
  try:yield draw
  finally:browser.close()

def stock(img,brand,phase,kind='full',cx=.5,cy=None,move=0,zoom=1):
 # Feed a decoded image/video frame. Move is total horizontal travel in output px.
 full=kind=='full'
 w,h={'full':(W,H),'split':(1052,930),'drop':(1038,934)}[kind]
 ih,iw=img.shape[:2]
 z=max(h/ih,(w+155)/iw)*zoom
 a=pan(img,w,h,z,iw*cx+move*(phase-.5)/z,ih*(cy if cy is not None else (.47 if full else .51)))
 if full:
  v=fade([0,.92,400,1,765,1,980,.61,1130,.54,1290,.62,1560,.89,1920,1])
  mix=fade([0,0,1220,0,1380,.31,1540,.57,1780,.66,1920,.76])
 else:
  v=fade([0,1,362,1,610,.74,763,.62,940,.61])[:h]
  mix=fade([0,0,455,0,712,.31,941,.54])[:h]
 tone=np.array(color(brand['tone']),dtype='f')
 gain=np.array(brand.get('gain_bgr',[1,1,1]),dtype='f')
 return np.clip(a*(v*(1-mix)*gain)+mix*tone,0,255).astype('uint8')

def composite(a,ov,kind='speaker',bottom=None,dt=0,surface='#ffffff'):
 if kind=='speaker':
  apply(a,ov)
  return a
 if kind=='full':
  apply(a,ov)
  return np.clip(a.astype('int16')+scan,0,255).astype('uint8')
 if kind not in ['split','drop'] or bottom is None:raise ValueError(kind)
 drop=kind=='drop'
 k=(1-circ((dt+6)/32))/(1-circ(6/32)) if drop else 0
 dy=round(-504*k)
 out=np.full(shape,color(surface),np.uint8)
 roundcopy(out,a,21 if drop else 14,14+dy,20 if drop else 23)
 z=1+.409*k
 low=cv.resize(bottom,(round(a.shape[1]*z),round((940 if drop else 930)*z)))
 roundcopy(out,low,(W-low.shape[1])//2,round(962-387*k) if drop else 974,21)
 apply(out,ov,dy)
 return out

def schedule(markers):
 rows=[]
 for mark in markers:
  f,name,*gain=mark
  for delta,p,l,*args in PRESETS[name]:
   rows.append([f+delta,p,l+(gain[0] if gain else 0),*args])
 return rows

def mix(voice,events,music=None,ducks=(),voice_level=-15,bed_level=-30):
 # One stereo 48k timeline per process. Do not normalize already mastered audio twice.
 global N,fx,notes
 N=len(voice)
 if voice.shape!=(N,2) or not np.any(voice):raise ValueError('Need stereo voice')
 vo=norm(voice.astype(float),voice_level)
 fx=np.zeros_like(vo);notes=[]
 for row in events:cue(*row)
 total=vo+fx
 if music is not None:
  if music.shape!=vo.shape or not np.any(music):raise ValueError('Match bed to timeline')
  bed=norm(music.astype(float),bed_level)
  for f in ducks:
   bed*=np.interp(np.arange(N)/S-f/30,[-.57,-.24,.02,.58],[1,.035,.035,1])[:,None]
  total+=bed
 trim=db(-14.3-m.integrated_loudness(total))
 peaks=maximum_filter1d(np.max(abs(total),axis=1),size=1201)[::48]
 gain=np.minimum(trim,db(-2.25)/np.maximum(peaks,1e-9))
 gain=np.interp(np.arange(N)/48,np.arange(len(gain)),gaussian_filter1d(gain,2.5))[:,None]
 out=total*gain
 if not np.isfinite(out).all():raise ValueError('Non-finite mix')
 return out,notes

