# تنفيذ الستايل

المكتبة في D:/Montage-02/Master-Editing-Library/style-sedate ويمكن ضبط SEDATE_HOME لنقلها. تجد الفيلم المعتمد في reference/CLV_R6_Sedate_v2.mp4 وقياساته في reference/source ومنها titles_v2.js.txt وrender_v2.py.txt وshots_v2.json.txt وsound_v2.py.txt. أرشيف للقراءة فقط فيه مسارات تاريخية. استخدم scripts/sedate.py وtype.js وpresets.json للريل الجديد. احفظ توقيتات الريل الجديد في سكريبت محلي تحت فولدره. مكتبة assets تضم fonts وSFX وstock مع sources.txt. تأكد من رخصة الاستخدام حسب العميل.

## مواصفات المرجع
المقاس 1080×1920 و30fps و48k stereo. تايم لاين القياس 1647 فريم. حوّل التوقيتات من كلام الريل الجديد، وحافظ على منحنيات الحركة بالثواني. امتد الهوك 113 فريم. فريمات 1 و3 و5 ومضات سيلويت اختيارية بقناع شخص حقيقي. الفريمات 2 و4 و8 لتمهيد 76px عند y929 ثم 16 لكلمة 129px عند 1048 ثم 27 كبسولة بارتفاع 73 وخط 54. عند 43 جملة جديدة ثم شريط يبدأ 46 ويكشف يمين لشمال وكلمتين 54 و60. عند 74 و80 تمهيد 86 ثم ضربة 102، من 298 إلى 258 في خمس فريمات حول y1177. الفلاش 37% ثم 13% ثم 2.5% من فريم قبل الضربة. عودة للواسع عند 113.
المرجع الخاص بالمكتب استخدم primary #804226 وaccent #F9C17E وink #FFFAF2 وsecondary #B16536 وsoft #FFE5C1 وsurface #FFFCF7 وalert #FF3935 وtone #653719. معاملات gain_bgr للبي رول وحده [0.935,0.979,1.027]. اختار القيم حسب هوية كل ريل.
المقاسات في المتن 66–79 ثم 93–120، عرض آمن 875 والشريط 826. النص الوسطي y1020–1200، التقسيم y679–799. بي رول كامل يبدأ 157 و644 و749 و1016 و1296 و1459. التقسيم 388 و813 و1218، الثاني دخول منزلق. الست فيديوهات والثلاث صور مثال للكثافة. في الكامل فقط ملمس خطوط خفيف وإيقاع متقطع باختيار فريم المصدر ceil(floor(t*8/17)*17/8) محليًا إذا خدم الصورة. زوم الواسع في المرجع 1.045–1.152 والمتوسط 1.66–2.087. اعمل إعادة تأطير حسب موضع العين. نهاية مستقلة للعميل بعد الكلام، في المرجع f1566–1647.

## تشغيل المكونات
أضف مسار scripts المطلق من جوار السكيل إلى sys.path. تحتاج Python وOpenCV وnumpy وscipy وsoundfile وpyloudnorm وPlaywright وChromium الموجود في كاش Hyperframes أو SEDATE_CHROME وffmpeg. الشغل على صور BGR 1080×1920، والفريمات تبدأ بصفر. المثال ده لعميل مختلف، بدّل بياناته.
```python
import sedate as s
brand=dict(primary='#143E45',accent='#93F4DB',ink='#FFFDF7',secondary='#26615B',soft='#D9F4EC',surface='#FFFAF3',alert='#FF3935',tone='#103E42')
with s.graphics(brand) as draw:
    rows=[['stack','كل@120 خطوة@124','بتفرق@131',131,'bar',1140,110]]
    overlay=draw(140,rows)
    frame=s.composite(s.grade(frame,s.wide),overlay)
events=s.schedule([(3.1,'intro'),(102,'warning'),(131,'tick')])
master,cues=s.mix(voice,events,music,ducks=[102])
```
افتح graphics مرة للريل كله. عرّف regular وbold كمسارات خطوط اختيارية. ابعت لكل فريم أوامر الجملة اللي لسه معروضة بس. صيغ type.js بعد حذف الوسيط f هي أسماء الأوامر في rows. التوقيت كلمة@فريم مطلق. استخدم speaker للاسم والصفة، labelLine لسطر، pop للكبسولة، reveal للشريط، punch للكلمة القوية، group أو badge للرمز وchips لبديلين وbubble لكلمة جانبية. الألوان $ink و$accent و$soft و$alert و$primary و$secondary. راجع العرض، وقسّم الجمل الطويلة قبل تصغيرها. متعملش scale لمحور واحد.
للصورة استخدم intro(f,b,cx,cy,zoom,turn,hitframe,net=None) للهوك الانفعالي. net اختياري من onnxruntime لموديل u2net_human_seg. استخدم pan وgrade مع wide أو mid. استعمل stock(img,brand,phase,kind,cx,cy,move,zoom) على فريم الفيديو المتحرك، phase من صفر لواحد وموضع المركز نسبي. بعدها composite(top,overlay,kind,bottom,dt,surface) حيث kind إما full أو split أو drop. في التقسيم bottom هو كادر المتكلم وdt فريمات من بداية التقسيم. استخدم FFmpeg لترميز BT.709 H264 CRF15 AAC 288k.
للصوت مرّر مصفوفتين ستيريو float بطول متساو، 1600 عينة لكل فريم. أحداث schedule هي فريم واسم وتعديل ديسيبل اختياري. warning يجمع رايزر قبل الضربة بخمس فريمات وخمس طبقات ضربة. tick زوج بفارق 1.88 فريم عند -21 و-24. الخيارات intro وair وcut0 إلى cut3 وhit وaccent وpaper وslide وpencil وoutro. اضبطها على الخامة الجديدة. مرجع events.json يحفظ كل الـ84 طبقة الأصلية بترتيب التنفيذ ويمكن تمريره مباشرة إلى mix للمقارنة. أزواج التكات 15 اتحرك منها 9 فقط. مكس المرجع صوت -15 وموسيقى -30 وهدف -14.3 LUFS. راجع الذروة بعد AAC ومونو 300–4400Hz. اختار موسيقى مناسبة، ووصفة النغمات الأصلية محفوظة في reference/source/pad.py.txt.
