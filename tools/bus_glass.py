import json,base64,struct,sys
src,dst=sys.argv[1],sys.argv[2]
m=json.load(open(src));o=m['objects']['body']
P=struct.unpack('<%dh'%(len(base64.b64decode(o['p']))//2),base64.b64decode(o['p']))
Ib=base64.b64decode(o['i']);I=list(struct.unpack('<%dH'%(len(Ib)//2),Ib))
V=lambda k:(P[3*k]/1000,P[3*k+1]/1000,P[3*k+2]/1000)
groups={}
moved=0
for name,st,n in o['g']:
  for t in range(st,st+n,3):
    a,b,c=V(I[t]),V(I[t+1]),V(I[t+2]);cz=(a[2]+b[2]+c[2])/3;cy=(a[1]+b[1]+c[1])/3;cx=(a[0]+b[0]+c[0])/3
    u=[b[i]-a[i] for i in range(3)];v=[c[i]-a[i] for i in range(3)];nz=u[0]*v[1]-u[1]*v[0];nn=sum(x*x for x in (u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],nz))**0.5 or 1
    g=name
    if name in ('col_034c54','col_263b40'): g='strata_glass'
    elif name=='col_0b0d11' and cz<-5.7 and 1.85<cy<2.85: g='strata_glass';moved+=1
    if name in ('col_0b0d11','col_263b40') and -5.6<cz<-4.3 and 1.85<cy<2.8 and abs(nz/nn)>0.5: dropped=globals().get('dropped',0)+1; globals()['dropped']=dropped; continue
    groups.setdefault(g,[]).extend(I[t:t+3])
NI=[];G=[]
for g,L in groups.items(): G.append([g,len(NI),len(L)]);NI+=L
o['i']=base64.b64encode(struct.pack('<%dH'%len(NI),*NI)).decode();o['g']=G
json.dump(m,open(dst,'w'),separators=(',',':'))
print('dropped',globals().get('dropped',0),'windshield tris',moved,'groups',[(g[0],g[2]) for g in G])
