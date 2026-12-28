import json,struct,base64,math
from pathlib import Path
from collections import defaultdict
import numpy as np
root=Path(__file__).resolve().parent
src=root.parent
params=json.loads((src/'bathroom_2D/bathroom_parameters.json').read_text())
raw=(src/'base_211'/'model.glb').read_bytes()
size=struct.unpack_from('<I',raw,12)[0]
g=json.loads(raw[20:20+size])
buf=bytearray(raw[28+size:])
nodes=g['nodes']
html=(src/'base_211'/'viewer.html').read_text()
def get(key):
 pos=html.index('window.'+key+'=')+len(key)+8
 return json.JSONDecoder().raw_decode(html,pos)[0]
sections=[q for q in get('sections') if not q[0].startswith('Doors__01_06') or q[0].endswith('Trim')]
mats={m['name']:i for i,m in enumerate(g['materials'])}
for name,rgb in [('Porcelain',[.88,.9,.91]),('Shell',[.66,.7,.71]),('Ash',[.65,.53,.4]),('Nickel',[.38,.43,.47]),('Inset',[.045,.067,.08]),('Mirror',[.38,.58,.67]),('LED',[1,1,.95]),('Waterline',[.49,.68,.72])]:
 mats[name]=len(g['materials'])
 m=dict(name=name,pbrMetallicRoughness=dict(baseColorFactor=rgb+[1],metallicFactor=.55 if name=='Nickel' else 0,roughnessFactor=.32))
 if name=='LED':m['emissiveFactor']=[1,1,.92]
 g['materials'].append(m)
P='Porcelain';A='Ash';S='Shell';M='Nickel';I='Inset';W='Waterline'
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
part='Bath'
box(S,740,0,0,1600,700,120)
bowl(1540,350,1600,700,600,120,75,60,155)
box(P,815,675,40,1450,25,555)
tube(M,(2170,350,155),(2170,350,160),27)
box('Glazing',1640,688,600,700,12,1500)
box(M,2325,686,600,15,16,1500)
part='Shower'
pipe(M,15,(2300,350,800),(2300,350,2150),(2000,350,2150))
tube(M,(2000,350,2110),(2000,350,2150),110,24)
tube(M,(2300,225,800),(2300,475,800),30)
pipe(M,16,(2300,350,800),(2050,300,800),(2050,300,760))
pipe(M,8,(2300,425,800),(2240,490,690),(2230,580,740),(2270,575,1160))
tube(M,(2270,575,1160),(2220,575,1270),26)
part='Laundry'
box(S,0,0,0,50,600,2570);box(S,690,0,0,50,700,2570)
box(M,50,0,850,640,610,40)
for part,z in [('Washer',0),('Dryer',890)]:
 box(P,70,60,z,600,529,850)
 for y,r,m in [(589,220,M),(596,195,I),(603,155,'Mirror')]:
  tube(m,(370,y,z+395),(370,y+7,z+395),r,32)
 box(I,383,589,z+731,240,8,66)
 box(S,102,589,z+721,151,7,82)
 tube(M,(312,589,z+765),(312,608,z+765),32)
part='Vanity'
box(A,1968,700,300,372,700,455)
for z in [300,530]:
 box(A,1950,700,z,18,700,222);box(M,1943,950,z+187,7,200,9)
box(S,1950,1400,300,390,20,575)
bowl(2116,1050,332,700,875,755,70,42,780)
box(P,2282,700,755,58,700,120)
tube(M,(2116,1050,780),(2116,1050,784),18)
pipe(M,14,(2310,1050,875),(2310,1050,1010),(2185,1050,1010),(2185,1050,982))
box('LED',2310,700,1060,30,700,930)
box('Mirror',2307,715,1075,3,670,900)
part='Geberit'
box(S,2110,1420,0,230,870,2570)
box(P,2090,1420,0,20,870,1200)
for z,h in [(1200,696),(1900,670)]:box(A,2090,1643,z,20,647,h)
box(A,2090,1420,1200,20,220,1370)
box(M,2080,1770,870,10,240,148)
for y,r in [(1847,23),(1940,37)]:tube(P,(2076,y,944),(2080,y,944),r)
part='WC'
bowl(1830,1890,520,352,435,180,158,47,257)
box(P,1970,1770,215,120,240,205)
part='Bidet'
pipe(M,9,(1740,2230,750),(1710,2200,490),(1740,2200,350),(1850,2200,320),(1915,2200,445),(1880,2220,750))
tube(M,(1740,2290,750),(1740,2200,750),38)
tube(M,(1880,2290,750),(1880,2220,750),23)
pipe(M,17,(1880,2220,712),(1880,2220,830),(1840,2200,830))
part='TowelRail'
for x in [1660,1960]:
 tube(M,(x,2220,1150),(x,2220,2150),15)
 for z in [1210,2090]:tube(M,(x,2220,z),(x,2290,z),10)
for z in range(1200,2110,100):tube(M,(1660,2220,z),(1960,2220,z),10)
part='Wardrobe'
for y in [1530,1891,2252]:box(A,590,y,0,332,18,2570)
box(A,590,1548,0,12,704,2570)
for z in [0,1000,1400,1800,2200,2552]:box(A,602,1548,z,320,704,18)
for y in [1560,1925]:
 box(S,610,y,70,300,310,855)
for y in [1530,1902]:box(A,922,y,0,18,368,2570)
for y in [1870,1930]:box(M,940,y,980,9,10,230)
# Concave room profile, triangulated as a fan from lower right
def prism(name,m,z,h):
 global part
 part=name
 a=[(x,y,z) for x,y in params['contour']];b=[(x,y,z+h) for x,y,_ in a]
 band(m,a,b)
 for f in [a,b]:
  for j in range(2,7):
   v=[f[1],f[j],f[(j+1)%7]]
   if f is a:v.reverse()
   face(m,*v)
prism('Zone','Zone',0,2570)
prism('Ceiling','Soffit',2570,130)
def attr(a):
 a=np.ascontiguousarray(a,dtype='<f4')
 v=len(g['bufferViews']);g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes,target=34962))
 buf.extend(a.tobytes());g['accessors'].append(dict(bufferView=v,componentType=5126,count=len(a),type='VEC3',min=a.min(0).tolist(),max=a.max(0).tolist()))
 return len(g['accessors'])-1
def put(name,m,points,id=None):
 v=np.array(points)/1000+params['origin_model_m']
 normals=np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])
 normals/=np.linalg.norm(normals,axis=1)[:,None]
 assert np.isfinite(normals).all()
 attrs=dict(POSITION=attr(v.reshape(-1,3)),NORMAL=attr(normals.repeat(3,axis=0)))
 mesh=dict(name=name,primitives=[dict(attributes=attrs,material=mats[m])])
 if id==None:
  id=len(nodes);nodes[84]['children'].append(id)
  nodes.append(dict(name=name,mesh=len(g['meshes']),extras=dict(category='Bathroom',item=part)))
  g['meshes'].append(mesh)
 else:
  g['meshes'][nodes[id]['mesh']]=mesh;nodes[id]['name']=name
  nodes[id]['extras']['category']='Bathroom'
nodes[59]['children'].remove(84);nodes[0]['children'].append(84)
nodes[84]=dict(name='Санузел',children=[])
for (part,m),points in tri.items():
 put('Rooms__Space_05__Zone' if part=='Zone' else 'Bath__'+part+'__'+m,m,points,80 if part=='Zone' else None)
nodes[80]['extras']=dict(category='Rooms',number=5,name='Санузел',design_m2=4.59,net_m2=params['area'])
# Reuse former zone mesh slot
g['meshes'][75]=g['meshes'].pop();nodes[-1]['mesh']=75
for j in range(31,35):
 nodes[17]['children'].remove(j);nodes[84]['children'].append(j)
 nodes[j]['extras'].update(category='Bathroom',swing='outward',angle_deg=90)
# Draw leaf with latch at the far end, hinge at corridor face
part='Door'
tri.clear()
box('OakA',0,0,12,610,42,1993)
for z in [220,1790]:box('Bronze',28,-1,z,554,44,9)
for y in [-50,42]:
 box('Bronze',510,y,970,50,50,52);box('Dark',426,y-8 if y<0 else y+50,988,122,8,17)
u=np.array([-.815,.579]);u/=np.linalg.norm(u)
v=np.array([-u[1],u[0]])
def move(x,y):
 return np.array([388.701611,1233.826739])+x*u+y*v
for j,m in enumerate(['OakA','Bronze','Dark'],32):
 name=nodes[j]['name']
 put(name,m,[[[*move(x,y),z] for x,y,z in f] for f in tri[part,m]],j)
sections.append([nodes[32]['name'],.012,2.005,[(move(x,y)/1000+[7.5,.64]).tolist() for x,y in [(0,0),(610,0),(610,42),(0,42)]]])
g['buffers'][0]['byteLength']=len(buf)
head=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode();head+=b' '*(-len(head)%4)
glb=struct.pack('<4sIII4s',b'glTF',2,28+len(head)+len(buf),len(head),b'JSON')+head+struct.pack('<I4s',len(buf),b'BIN\0')+buf
(root/'model.glb').write_bytes(glb)
data=get('apartment')
data['glb']=base64.b64encode(glb).decode()
data['report']='<h2>Санузел · 4,59 м²</h2><p>Зоны БТИ 5 и 6 объединены. Потолок 2570 мм. Проём 700 мм, открывание наружу. Общая площадь по БТИ сохранена.</p><h3>Архив исходных параметров до объединения</h3>'+data['report']
for key,value in [('apartment',data),('sections',sections)]:
 pos=html.index('window.'+key+'=')+len(key)+8
 _,end=json.JSONDecoder().raw_decode(html,pos)
 html=html[:pos]+json.dumps(value).replace('</','<\\/')+html[end:]
def sub(a,b):
 global html
 assert a in html,a
 html=html.replace(a,b)
sub(',"Balcony"]],rc={}',',"Balcony"],["Санузел","Bathroom"]],rc={}')
sub('t==="Ceiling"&&!Bt','(t==="Ceiling"||e.userData.item==="Ceiling"&&rc.Ceiling)&&!Bt')
sub('e.visible=rc[t]&&','e.visible=rc[t]&&(e.userData.item!=="Ceiling"||rc.Ceiling)&&')
sub('e.design_m2.toFixed(1)','e.design_m2.toFixed(e.number===5?2:1)')
sub('t.design_m2.toFixed(1)','t.design_m2.toFixed(t.number===5?2:1)')
sub('step=".05" id="cut"','step=".01" id="cut"')
sub('function mf(i){Yi(),','function mf(i){if(i.userData.number===5){nt("cut").value="2.57";qi()}Yi(),')
sub(',"Balcony"].includes(t)',',"Balcony","Bathroom"].includes(t)')
(root/'viewer.html').write_text(html)
