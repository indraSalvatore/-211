"""Append the 04.5 kitchen to the furnished apartment. Local mm from window/left wall."""
import base64, json, math, struct
from collections import defaultdict
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent/'output'
src=root/'bathroom_3D'
raw=(src/'model.glb').read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+size])
buf=bytearray(raw[28+size:])
nodes=g['nodes']
html=(src/'viewer.html').read_text()
def get(key):
 pos=html.index('window.'+key+'=')+len(key)+8
 return json.JSONDecoder().raw_decode(html,pos)[0]
mats={m['name']:i for i,m in enumerate(g['materials'])}
for name,rgb in {'Sage':(.30,.46,.39),'Birch':(.73,.48,.26),'Stone':(.84,.80,.71),'Coal':(.025,.037,.04),'Felt':(.23,.35,.31),'Shadow':(.11,.095,.075)}.items():
 mats[name]=len(g['materials'])
 g['materials'].append(dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=[*rgb,1],roughnessFactor=.62,metallicFactor=0)))
P,A,S,M,I,W='Porcelain','Birch','Sage','Nickel','Coal','Waterline'
D='Stone'
tri=defaultdict(list)
def face(m,a,b,c,*q):
 tri[part,m].append([a,b,c])
 if q:tri[part,m].append([a,c,q[0]])
def band(m,a,b):
 for j in range(len(a)):face(m,a[j-1],a[j],b[j],b[j-1])
def cap(m,a):
 o=np.mean(a,axis=0)
 for j in range(len(a)):face(m,o,a[j-1],a[j])
def box(m,x,y,z,w,d,h):
 a=[(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)]
 b=[(u,v,z+h) for u,v,_ in a]
 band(m,a,b);face(m,*a[::-1]);face(m,*b)
def tube(m,a,b,r,n=12):
 a,b=np.array(a),np.array(b);u=b-a;u=u/np.linalg.norm(u)
 v=np.cross(u,[0,0,1] if abs(u[2])<.95 else [1,0,0]);v/=np.linalg.norm(v)
 t=np.arange(n)*math.tau/n
 ring=r*(np.cos(t[:,None])*v+np.sin(t[:,None])*np.cross(u,v))
 band(m,a+ring,b+ring);cap(m,(a+ring)[::-1]);cap(m,b+ring)
def pipe(m,r,*pts):
 for a,b in zip(pts,pts[1:]):tube(m,a,b,r)
def ring(x,y,z,w,d,r):
 return [(x+sx*(w/2-r)+r*math.cos(t),y+sy*(d/2-r)+r*math.sin(t),z) for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]) for t in np.linspace(i*math.pi/2,(i+1)*math.pi/2,5)]
def bowl(x,y,w,d,h,z,r,lip,base):
 rings=[ring(x,y,z,w if part=='Bath' else w*.84,d if part=='Bath' else d*.84,r if part=='Bath' else r*.74),ring(x,y,h,w,d,r),ring(x,y,h,w-2*lip,d-2*lip,r-lip*.5),ring(x,y,base,w-3*lip,d-3*lip,r-lip)]
 cap(P,rings[0][::-1])
 for a,b in zip(rings,rings[1:]):band(P,a,b)
 cap(W,rings[-1])
def rounded(m,x,y,z,w,d,h,r):
 a=ring(x,y,z,w,d,r);b=ring(x,y,z+h,w,d,r)
 cap(m,a[::-1]);band(m,a,b);cap(m,b)
def disk(m,x,y,z,r,h):tube(m,(x,y,z),(x,y,z+h),r,32)

part='Plinth'
box('Shadow',2160,740,0,580,2170,120)
box('Shadow',970,2380,0,1190,530,120)
part='Worktop'
box(D,2070,740,870,700,2250,30)
for x,y,w,d in [(950,2290,260,700),(1690,2290,380,700),(1210,2290,480,130),(1210,2845,480,145)]:
 box(D,x,y,870,w,d,30)
part='Sink'
# Rim bridges the rectangular cutout
a=ring(1450,2632,905,506,452,31)
b=ring(1450,2600,905,436,330,38)
c=ring(1450,2600,721,380,275,45)
band(M,a,b);band(M,b,c);cap(M,c)
d=ring(1450,2632,899,506,452,31);band(M,d,a)
disk(I,1450,2600,721,40,4);disk(M,1450,2600,725,28,2)
for x,h,r in [(1450,1200,13),(1590,1090,7)]:
 disk(M,x,2810,905,r*2,16)
 pipe(M,r,(x,2810,915),(x,2810,h),(x,2650,h),(x,2650,h-50))
part='Filter'
disk('Shell',1450,2600,378,100,343)
for x in [1590,1660,1730]:disk(P,x,2700,270,30,350)
pipe(M,20,(1450,2600,500),(1240,2600,500),(1240,2600,350),(1240,2840,350),(1240,2840,430),(1240,2940,430))
part='Lower'
for x,w in [(950,100),(1850,220)]:
 box(A,x,2310,120,w,660,750)
box(A,1050,2330,120,800,640,18)
box(A,2100,2310,120,640,660,750)
part='SinkDoors'
for x in [1050,1450]:
 box(A,x+2,2310,120,396,19,744)
 box(M,x+125,2292,810,150,18,10)
for y,w in [(740,450),(1790,500)]:
 part='Drawers'+str(w)
 box('Shadow',2120,y,120,600,w,750)
 for z,h in [(120,310),(430,270),(700,170)]:
  box(A,2100,y+2,z+2,20,w-4,h-6)
  box(M,2080,y+w/2-85,z+h-45,20,170,9)
part='Oven'
box(A,2100,1190,120,630,600,145)
box(I,2095,1193,265,622,594,604)
box('Inset',2090,1230,309,5,520,380)
box(M,2050,1260,723,45,460,18)
for y in [1270,1710]:tube(M,(2075,y,806),(2095,y,806),26,24)
rounded(I,2410,1490,900,530,600,10,19)
for x in [2300,2540]:
 for y in [1340,1640]:
  disk(M,x,y,910,82,6);disk(I,x,y,916,62,11)
  for s in [-1,1]:
   box(I,x+s*81-24,y-6,915,48,12,23);box(I,x-6,y+s*81-24,915,12,48,23)
for y in range(1385,1600,70):disk(M,2185,y,911,18,20)
part='Fridge'
box('Shell',2091,75,0,629,595,1900)
for z,h in [(4,644),(658,1242)]:
 rounded('Shell',2068,372.5,z,46,595,h,16)
box(I,2054,82,648,42,581,10)
box(I,2043,148,1230,3,44,220)
box('LED',2041,157,1400,2,26,6)
part='Divider'
box(S,2120,722,0,650,18,2100)
part='Upper'
def upper(y,w,z,h):
 box('Shadow',2390,y,z,379,w,h)
 box(S,2370,y+2,z+2,20,w-4,h-4)
for y,w in [(0,370),(370,370),(740,450),(1190,600),(1790,400)]:
 upper(y,w,2100,470)
 if y>=740:
  z=1700 if y==1190 else 1500
  upper(y,w,z,2100-z)
  if z==1500:box('LED',2430,y+20,1496,18,w-40,4)
part='Hood'
box(M,2370,1190,1675,395,600,25)
for y in range(1240,1750,20):box(I,2410,y,1673,280,8,2)
part='Upper'
for x,w in [(950,600),(1550,420)]:
 box(S,x+2,2590,2102,w-4,400,466)
 z=1890 if x==950 else 1500
 box(S,x+2,2590,z+2,w-4,400,2096-z)
part='Microwave'
box(I,953,2590,1500,594,293,390)
box('Inset',979,2585,1540,410,6,310)
tube(M,(1470,2575,1600),(1470,2590,1600),33,24)
box('LED',1435,2588,1790,70,2,10)
part='Boiler'
rounded(P,2280,2867,1500,400,246,725,15)
box('Shell',2110,2738,1550,340,9,115)
for x in [2170,2390]:tube(M,(x,2728,1600),(x,2740,1600),22)
disk('Shell',2280,2867,2225,54,345)
for x in [2140,2220,2390]:
 pipe(M,10,(x,2870,1500),(x,2870,1220),(x,2990,1220))
 box('Bronze',x-24,2852,1310,48,36,14)
for part,x,y,w,d in [('FoldA',1972,2590,396,18),('FoldB',2370,2192,18,396)]:
 for z,h in [(1500,600),(2100,470)]:box(S,x,y,z+2,w,d,h-4)
part='Dining'
disk(M,460,820,0,230,18);disk(A,460,820,18,80,699)
disk(A,460,820,717,450,33)
for y,s in [(205,-1),(1490,1)]:
 rounded('Felt',205,y,425,380,380,50,53)
 for dx in [-135,135]:
  for dy in [-125,125]:tube(A,(205+dx,y+dy,0),(205+dx,y+dy,425),17)
  tube(A,(205+dx,y+s*158,458),(205+dx,y+s*158,808),14)
 rounded('Felt',205,y+s*160,690,360,48,140,21)
part='Door'
# Open towards the corridor, outside the 750 mm clear jambs
box(A,34,3578,10,41,750,1990)
box(M,75,4190,987,53,95,21)
def attr(a):
 a=np.ascontiguousarray(a,dtype='<f4')
 v=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=34962))
 buf.extend(a.tobytes());g['accessors'].append(dict(bufferView=v,componentType=5126,count=len(a),type='VEC3',min=a.min(0).tolist(),max=a.max(0).tolist()))
 return len(g['accessors'])-1
def put(name,m,points,id=None):
 v=np.array(points)[:,::-1,:]*[.001,-.001,.001]+[7.07,6.54,0.]
 normals=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 normals/=np.linalg.norm(normals,axis=1)[:,None]
 assert np.isfinite(normals).all()
 attrs=dict(POSITION=attr(v.reshape(-1,3)),NORMAL=attr(normals.repeat(3,axis=0)))
 mesh=dict(name=name,primitives=[dict(attributes=attrs,material=mats[m])])
 group['children'].append(len(nodes))
 nodes.append(dict(name=name,mesh=len(g['meshes']),extras=dict(category='Kitchen',item=part)))
 g['meshes'].append(mesh)
group=dict(name='Кухня 04.5',children=[])
nodes[0]['children'].append(len(nodes));nodes.append(group)
for (part,m),points in tri.items():
 put('Kitchen__'+part+'__'+m,m,points)
g['buffers'][0]['byteLength']=len(buf)
head=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
glb=struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(buf),len(head),b'JSON')+head+struct.pack('<I4s',len(buf),b'BIN\0')+buf
(root/'model.glb').write_bytes(glb)
data=get('apartment')
data['glb']=base64.b64encode(glb).decode()
assert get('apartment')['glb']==base64.b64encode(raw).decode()
data['report']='<h2>Кухня 04.5</h2>Эскизная расстановка. Гарнитур до 2570 мм, стены исходной модели 2700 мм. Проверить газовое оборудование, вентиляцию и размещение СВЧ до изготовления.'+data['report']
pos=html.index('window.apartment=')+len('window.apartment=')
_,end=json.JSONDecoder().raw_decode(html,pos)
html=html[:pos]+json.dumps(data).replace('</','<\\/')+html[end:]
def sub(a,b):
 global html
 assert html.count(a)==1,a
 html=html.replace(a,b)
sub('["Санузел","Bathroom"]]', '["Санузел","Bathroom"],["Кухня 04.5","Kitchen"]]')
sub('<h2>Экспликация</h2>','''<div id="k45"><button id="solo45">Кухня 04.5 · 3D</button>
<div id="controls45" hidden><button id="fold45">Открыть шкаф котла</button><button id="sink45">Под мойкой</button><button id="upper45">Скрыть верх</button></div></div><h2>Экспликация</h2>''')
sub('</style>','''#k45 button{display:block;width:100%;margin:5px 0;padding:9px 5px;border-radius:8px;background:#e8f1ed;color:#23483f;font-size:13px}#k45 #solo45{background:#23695e;color:white}#k45 button:hover{filter:brightness(.93)}#controls45[hidden]{display:none}</style>''')
sub('function qi(){','''let kitchenSolo=false,kUpper=true,kSink=false,kFold=false;
function kitchenShown(e){
 if(!kitchenSolo)return true;
 if(e.name.startsWith("Floor__Finish_04__"))return true;
 if(eo(e)!=="Kitchen")return false;
 let p=e.userData.item;
 return p!=="Door" && !(p==="SinkDoors"&&kSink) && (kUpper||!["Upper","Hood","Microwave","FoldA","FoldB"].includes(p));
}
function qi(){''')
sub('e.visible=rc[t]&&','e.visible=kitchenShown(e)&&rc[t]&&')
sub('Dn("reset",()=>{Yi(),sc()})','''function foldKitchen(open){
 kFold=open;
 for(let e of ac){
 let b=e.userData.item==="FoldB";
 if(!b&&e.userData.item!=="FoldA")continue;
 let a=open?105*Math.PI/180:0, r=a+(b&&open?Math.PI/2:0);
 let x=b?9.44:9.04,y=3.95;
 let dx=b?.4:0,dy=b&&open?.024:0;
 e.rotation.z=r;
 e.position.set(9.04+dx*Math.cos(a)-dy*Math.sin(a)-x*Math.cos(r)+y*Math.sin(r),3.95+dx*Math.sin(a)+dy*Math.cos(a)-x*Math.sin(r)-y*Math.cos(r),0);
 }
 nt("fold45").textContent=open?"Закрыть шкаф котла":"Открыть шкаф котла";qi()
}
function soloKitchen(on){
 if(Bt)nt("orbit").click();
 nt("design211").style.display=on?"none":"";kitchenSolo=on;kUpper=true;kSink=false;foldKitchen(false);
 nt("solo45").textContent=on?"← Вся квартира":"Кухня 04.5 · 3D";
 nt("controls45").hidden=!on;nt("upper45").textContent="Скрыть верх";nt("sink45").textContent="Под мойкой";
 Yi();
 if(!on){sc();return}
 let toggle=nt("layers").lastChild.lastChild;if(!toggle.checked)toggle.click();
 let target=ks(8.52,1.18,-4.95);
 sc(0,target,Math.min(yn.right/2.42,yn.top/2.52));
 yn.position.copy(target).addScaledVector(ks(-.78,.83,-1.24).normalize(),22);
 Nn.update();yn.updateProjectionMatrix();qi();
}
nt("solo45").onclick=()=>soloKitchen(!kitchenSolo);
nt("fold45").onclick=()=>{kUpper=true;nt("upper45").textContent="Скрыть верх";foldKitchen(!kFold)};
nt("sink45").onclick=()=>{kSink=!kSink;nt("sink45").textContent=kSink?"Закрыть тумбу":"Под мойкой";qi()};
nt("upper45").onclick=()=>{kUpper=!kUpper;nt("upper45").textContent=kUpper?"Скрыть верх":"Показать верх";qi()};
for(let id of ["walk","rooms","view"])nt(id).addEventListener("click",()=>{if(kitchenSolo)soloKitchen(false)},true);
Dn("reset",()=>soloKitchen(false))''')
(root/'viewer.html').write_text(html)
