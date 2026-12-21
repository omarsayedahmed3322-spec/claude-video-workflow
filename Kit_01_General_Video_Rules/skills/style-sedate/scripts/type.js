const c=document.querySelector('canvas'),g=c.getContext('2d')
const {primary,accent:peach,ink:white,secondary:rust2,soft:cream,surface,alert}=window.brand
const lim=t=>Math.min(1,Math.max(0,t)),circ=t=>Math.sqrt(1-(1-lim(t))**2),back=(t,k=2.7)=>1+(k+1)*(lim(t)-1)**3+k*(lim(t)-1)**2
function box(x,y,w,h,r,col){g.fillStyle=col;g.beginPath();g.roundRect(x,y,w,h,r);g.fill()}

// Use native IBM Plex Arabic advances and one baseline per line.
function metrics(s,px,face='text'){
 g.font=px+'px '+face
 g.textAlign='right';g.textBaseline='alphabetic';g.direction='rtl'
 const m=g.measureText(s)
 return {width:m.width,up:m.actualBoundingBoxAscent,down:m.actualBoundingBoxDescent}
}
function line(f,parts,anchor,mid,px,face='text',color=white,align='center',shadow=false){
 const str=parts.map(a=>a[0]).join(' ')
 const m=metrics(str,px,face)
 let edge=anchor+(align==='center'?m.width/2:0)
 let baseline=mid+(m.up-m.down)*.5
 const gap=metrics(' ',px,face).width
 for(const [word,on,em] of parts){
   const size=metrics(word,px,face), t=f-on
   if(t>=0){
     g.save()
     if(shadow){g.shadowBlur=9;g.shadowOffsetY=3;g.shadowColor='rgba(20,9,3,.52)'}
     let dx=on<0?0:em?57*(1-circ(t/24)):29*(1-circ((t+4.6)/33.7))
     g.globalAlpha=on<0?1:1-(em?.62:.17)*Math.pow(em?.78:.90,t)
     g.fillStyle=color;g.fillText(word,edge+dx,baseline)
     g.restore()
   }
   edge-=size.width+gap
 }
 return m.width
}
function pill(s,cx,cy,px,h,pad){
 const m=metrics(s,px,'strong')
 const w=m.width+2*pad
 h=Math.max(h,m.up+m.down+22)
 box(cx-w/2,cy-h/2,w,h,h/2,primary)
 line(0,[[s,-1]],cx,cy,px,'strong')
}
function arr(t){return t.trim().split(' ').map(tok=>{let [w,k]=tok.split('@');if(!w||!k||!Number.isFinite(+k))throw Error(tok);return [w,+k]})}
function labelLine(f,str,y,size,weight='text',color=white,x=540,align='center',limit=875){
 const p=arr(str),all=p.map(w=>w[0]).join(' ')
 let px=Math.min(size,Math.floor(size*limit/metrics(all,size,weight).width))
 return line(f,p,x,y,px,weight,color,align,true)
}
function bar(f,str,y,size,start,col=primary){
 const words=arr(str),s=words.map(p=>p[0]).join(' ')
 let px=Math.min(size,Math.floor(size*826/metrics(s,size,'strong').width))
 const m=metrics(s,px,'strong'),w=m.width+52,h=m.up+m.down+31
 if(f<start-9)return
 let t=lim((f-start+15)/32),q=t<.5?.5*2**(20*t-10):1-.5*2**(-20*t+10)
 box(540+w/2-w*q,y-h/2,w*q,h,0,col)
 line(f,words,540,y,px,'strong',white,'center',true)
}
function badge(f,start,x,y,diameter,kind,fill=rust2){
 if(f<start)return
 const t=f-start
 let sc=.55+.45*back(t/13,2.5)
 g.save();g.translate(x+24*(1-back(t/12,1.5)),y);g.scale(sc*diameter/100,sc*diameter/100)
 box(-50,-50,100,100,50,fill)
 g.lineWidth=8;g.strokeStyle=white;g.lineCap='round';g.lineJoin='round';g.beginPath()
 const draw=(x1,y1,x2,y2,t)=>{g.moveTo(x1,y1);g.lineTo(x1+(x2-x1)*lim(t),y1+(y2-y1)*lim(t))}
 if(kind==='x'){draw(-19,-19,19,19,t/3);if(t>=3)draw(19,-19,-19,19,(t-3)/3)}
 else if(kind==='ok'){draw(-23,1,-8,17,t/2);if(t>=2)draw(-8,17,24,-15,(t-2)/4)}
 else if(kind==='+'){draw(-21,0,21,0,1);draw(0,-21,0,21,1)}
 else if(kind==='!'){draw(0,-24,0,6,1);draw(0,22,0,23,1)}
 else for(let i=0;i<4;i++){let u=i*Math.PI/4;draw(-22*Math.cos(u),-22*Math.sin(u),22*Math.cos(u),22*Math.sin(u),1)}
 g.stroke();g.restore()
}
function chips(f,items,rt,y){
 for(let [s,start] of items){
  let px=52,ww=metrics(s,px,'strong').width+115
  if(f>=start){
   let yy=y+26*(1-back((f-start)/11,3))
   box(rt-ww,yy-43,ww,86,43,surface)
   badge(f,start,rt-43,yy,72,'+')
   line(f,[[s,-1]],rt-93,yy,px,'strong',primary,'right')
  }
  rt-=ww+12
 }
}
function bubble(f,t,s,x,y,px=60){
 if(f<t)return
 let dx=54*(Math.exp(-(f-t)*.19)*Math.cos((f-t)*.42))
 pill(s,x+dx,y,px,80,37)
}
function stack(f,top,main,k,kind='bar',y=1130,size=110){
 labelLine(f,top,y-118,69)
 if(kind==='bar')bar(f,main,y,size,k)
 else labelLine(f,main,y,size,'strong',kind==='gold'?peach:cream)
}
function right(f,txt,y,px=78,x=965,wt='strong'){labelLine(f,txt,y,px,wt,white,x,'right',x-93)}
function group(f,tag,start,y,txt){
 badge(f,start,939,y,89,tag);right(f,txt,y,74,875,'text')
}

// Use a real brand mark separately if supplied. Never infer verification.
function speaker(f,name,role){
 if(!name)return
 const x=117-141.7*(1-circ(f/41.2))
 const w=Math.max(metrics(name,34,'strong').width,metrics(role,26).width)+42
 if(w>845) throw Error('Shorten lower third')
 box(x,1216,w,99,10,'rgba(0,0,0,.68)')
 line(f,[[name,-1]],x+w-19,1246,34,'strong',white,'right')
 line(f,[[role,-1]],x+w-19,1287,26,'text',cream,'right')
}
function punch(f,start,word,warn=false){
 if(f<start)return
 const q=1-circ((f-start)/5)
 const size=Math.min(258,Math.floor(258*750/metrics(word,258,'strong').width))
 g.save();g.shadowColor='rgba(24,12,12,.58)';g.shadowBlur=18;g.shadowOffsetY=5
 line(f,[[word,-1]],540,1177+11*q,size*(1+40*q/258),'strong',warn?alert:peach)
 g.restore()
}
function pop(f,start,s,x=540,y=1166){
 if(f>=start)pill(s,x,y+27*(1-back((f-start)/13.6)),54,73,34)
}
function reveal(f,start,str,y=1100){
 const words=arr(str),s=words.map(p=>p[0]).join(' ')
 const big=Math.min(124,Math.floor(124*826/metrics(s,124,'strong').width))
 const m=metrics(s,big,'strong'),w=m.width+56,h=m.up+m.down+32
 if(f>=start){
  const t=lim((f-start+7)/33),q=t<.5?.5*2**(20*t-10):1-.5*2**(-20*t+10)
  box(540+w/2-w*q,y-h/2,w*q,h,0,primary)
 }
 line(f,words,540,y,big,'strong')
}
const ops={stack,right,group,labelLine,bar,badge,chips,bubble,speaker,punch,pop,reveal}
const colors={'$accent':peach,'$ink':white,'$soft':cream,'$secondary':rust2,'$primary':primary,'$alert':alert}
window.paint=(f,rows)=>{
 g.clearRect(0,0,1080,1920)
 for(const [op,...args] of rows){
  if(!Object.hasOwn(ops,op))throw Error(op)
  ops[op](f,...args.map(a=>typeof a==='string'&&Object.hasOwn(colors,a)?colors[a]:a))
 }
 const tmp=document.createElement('canvas')
 tmp.width=1080;tmp.height=1000
 tmp.getContext('2d').drawImage(c,0,-450)
 return [450,tmp.toDataURL().split(',')[1]]
}
