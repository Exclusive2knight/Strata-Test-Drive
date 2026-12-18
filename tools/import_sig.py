"""Convert one of the textured US signal/camera GLBs (Traffic Signals & Cameras pack) into a flat-colour game prop: props/<key>.json
   python3 tools/import_sig.py in.glb key [--root NODE] [--frame vertical|doghouse|fya4|none] [--lensz 0.14] [--recolor matname=r,g,b ...] [--skipre REGEX]
Full node transforms; textured materials get their texture's average colour times the factor; every lens uses its OFF material (the game lights
lenses itself); --frame moves the head so its middle lens is at the origin with the lens faces at z=--lensz (the game's head frame), and prints
where each lens ended up. Output format matches tools/import_prop.py."""
import json,struct,sys,base64,io,re
import numpy as np
from PIL import Image
src,key=sys.argv[1],sys.argv[2];A=sys.argv
def opt(n,d=None):return A[A.index(n)+1] if n in A else d
ROOT=opt('--root');SKR=[x for x in (opt('--skiproot') or '').split(',') if x];SX=float(opt('--sx','1'));MIRX='--mirrorx' in A;FRAME=opt('--frame','none');LZ=float(opt('--lensz','0.14'));SKIPRE=re.compile(opt('--skipre')) if opt('--skipre') else None;ONLYRE=re.compile(opt('--onlyre')) if opt('--onlyre') else None
REC={};
for i,a in enumerate(A):
    if a=='--recolor':k,v=A[i+1].split('=');REC[k]=[float(x) for x in v.split(',')]
b=open(src,'rb').read();l=struct.unpack('<I',b[12:16])[0];J=json.loads(b[20:20+l]);o=20+l;bl=struct.unpack('<I',b[o:o+4])[0];BIN=b[o+8:o+8+bl]
CT={5126:np.float32,5123:np.uint16,5125:np.uint32,5121:np.uint8};NC={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}
def acc(i):
    a=J['accessors'][i];bv=J['bufferViews'][a['bufferView']];off=bv.get('byteOffset',0)+a.get('byteOffset',0);n=NC[a['type']];dt=CT[a['componentType']];cnt=a['count'];stride=bv.get('byteStride',0);isz=np.dtype(dt).itemsize*n
    if stride and stride!=isz:raw=np.frombuffer(BIN,dtype=np.uint8,count=stride*cnt,offset=off).reshape(cnt,stride)[:,:isz].copy();return np.frombuffer(raw.tobytes(),dtype=dt).reshape(cnt,n)
    return np.frombuffer(BIN,dtype=dt,count=cnt*n,offset=off).reshape(cnt,n)
par={}
for i,n in enumerate(J['nodes']):
    for c in n.get('children',[]):par[c]=i
def lm(n):
    if 'matrix' in n:return np.array(n['matrix'],float).reshape(4,4).T
    t=n.get('translation',[0,0,0]);q=n.get('rotation',[0,0,0,1]);sc=n.get('scale',[1,1,1]);x,y,z,w=q
    R=np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
    M=np.eye(4);M[:3,:3]=R*np.array(sc);M[:3,3]=t;return M
def wm(i):
    M=lm(J['nodes'][i])
    while i in par:i=par[i];M=lm(J['nodes'][i])@M
    return M
def under(i,r):
    while True:
        if i==r:return True
        if i not in par:return False
        i=par[i]
rootI=None
if ROOT:rootI=[i for i,n in enumerate(J['nodes']) if n.get('name')==ROOT][0]
texc={}
def texmean(ti):
    if ti in texc:return texc[ti]
    img=J['images'][J['textures'][ti]['source']];bv=J['bufferViews'][img['bufferView']];raw=BIN[bv.get('byteOffset',0):bv.get('byteOffset',0)+bv['byteLength']]
    im=np.asarray(Image.open(io.BytesIO(raw)).convert('RGBA')).astype(float)/255.0;lin=np.power(im[...,:3],2.2).mean((0,1));texc[ti]=list(np.power(lin,1/2.2))+[im[...,3].mean()];return texc[ti]
def matcol(mi):
    M=J['materials'][mi];pb=M.get('pbrMetallicRoughness',{});c=list(pb.get('baseColorFactor',[1,1,1,1]))
    if 'baseColorTexture' in pb:t=texmean(pb['baseColorTexture']['index']);c=[c[0]*t[0],c[1]*t[1],c[2]*t[2],c[3]]
    nm=M.get('name','')
    for k,v in REC.items():
        if k==nm:c=v+[1]
    return [round(c[0],4),round(c[1],4),round(c[2],4),round(c[3] if M.get('alphaMode')=='BLEND' else 1,3),0,round(pb.get('metallicFactor',0),2),round(pb.get('roughnessFactor',0.6),2),nm]
bymat={};lenses=[]
for i,n in enumerate(J['nodes']):
    if 'mesh' not in n:continue
    if rootI is not None and not under(i,rootI):continue
    if SKIPRE and SKIPRE.search(n.get('name','')):continue
    if any(under(i,[j for j,m in enumerate(J['nodes']) if m.get('name')==r][0]) for r in SKR):continue
    if ONLYRE and not ONLYRE.search(n.get('name','')):continue
    WM=wm(i);ex=n.get('extras',{})
    for pr in J['meshes'][n['mesh']]['primitives']:
        P0=acc(pr['attributes']['POSITION']).astype(float);P=P0@WM[:3,:3].T+WM[:3,3];N=acc(pr['attributes']['NORMAL']).astype(float)@np.linalg.inv(WM[:3,:3])
        I=acc(pr['indices']).reshape(-1).astype(np.int64) if 'indices' in pr else np.arange(len(P))
        m=pr.get('material',0)
        if ex.get('hook')=='signal_lens':m=ex.get('off_material_index',m);lenses.append({'color':ex.get('color'),'ind':ex.get('indication'),'sec':ex.get('section'),'c':((P.min(0)+P.max(0))/2),'zf':P[:,2].max(),'name':n.get('name')})
        bymat.setdefault(m,[]).append((P,N,I))
off=np.zeros(3)
if FRAME!='none' and lenses:
    L=sorted(lenses,key=lambda q:-q['c'][1]);zf=max(q['zf'] for q in L)
    if FRAME=='vertical':ref=[q for q in L if q['color']=='yellow'][0]['c'];off=np.array([-ref[0],-ref[1],LZ-zf])
    elif FRAME=='doghouse':red=[q for q in L if q['color']=='red'][0]['c'];yb=[q for q in L if q['color']=='yellow'][0]['c'];off=np.array([-red[0],-yb[1],LZ-zf])
    elif FRAME=='fya4':ys=sorted(q['c'][1] for q in L);off=np.array([-np.mean([q['c'][0] for q in L]),-(ys[1]+ys[2])/2,LZ-zf])
mats=[];objs={};cur=None;oi=0
def newobj():
    global cur,oi
    cur={'P':[],'N':[],'I':[],'g':[],'nv':0};objs['body' if oi==0 else 'body%d'%(oi+1)]=cur;oi+=1
newobj();allP=[]
for m,lst in sorted(bymat.items()):
    mats.append(matcol(m));mi=len(mats)-1
    for P,N,I in lst:
        P=P+off
        if SX!=1:P=P*np.array([SX,1,1]);N=N/np.array([SX,1,1])
        if MIRX:P=P*np.array([-1,1,1]);N=N*np.array([-1,1,1]);I=I.reshape(-1,3)[:,::-1].reshape(-1)
        if cur['nv']+len(P)>65000:newobj()
        st=sum(len(x) for x in cur['I'])
        cur['I'].append(I+cur['nv']);cur['P'].append(P);cur['N'].append(N);cur['nv']+=len(P);allP.append(P)
        if cur['g'] and cur['g'][-1][0]==mi and cur['g'][-1][1]+cur['g'][-1][2]==st:cur['g'][-1][2]+=len(I)
        else:cur['g'].append([mi,st,len(I)])
out={'objects':{},'mats':mats,'nodes':{},'parts':{}}
A0=np.concatenate(allP);KK=1000 if np.abs(A0).max()<32 else int(32000//np.abs(A0).max())
if KK!=1000:out['k']=KK
for k,o in objs.items():
    if not o['P']:continue
    P=np.concatenate(o['P']);N=np.concatenate(o['N']);I=np.concatenate(o['I'])
    nl=np.linalg.norm(N,axis=1,keepdims=True);nl[nl==0]=1;N=N/nl
    out['objects'][k]={'p':base64.b64encode(np.round(P*KK).astype('<i2').tobytes()).decode(),'n':base64.b64encode(np.clip(np.round(N*127),-127,127).astype('i1').tobytes()).decode(),'i':base64.b64encode(I.astype('<u2').tobytes()).decode(),'g':o['g']}
out['min']=[round(float(v),3) for v in A0.min(0)];out['max']=[round(float(v),3) for v in A0.max(0)]
json.dump(out,open('props/%s.json'%key,'w'),separators=(',',':'))
print(key,'verts',len(A0),'tris',sum(len(np.concatenate(o['I'])) for o in objs.values() if o['I'])//3,'bounds',out['min'],out['max'])
for q in sorted(lenses,key=lambda q:-q['c'][1]):c=(q['c']+off)*(np.array([-1,1,1]) if MIRX else 1);print('  lens',q['color'],q['ind'],'sec',q['sec'],'at',[round(float(v),3) for v in c],'face z',round(float(q['zf']+off[2]),3))
