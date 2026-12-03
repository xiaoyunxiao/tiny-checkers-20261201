import json,os,sys,urllib.request
U=os.environ.get("MAKEFUN_ENV_URL") or sys.exit("no env")
F="abcdefgh"
NB=[[-1]*4 for _ in range(32)]
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1)
 for d,(a,b) in enumerate(((1,1),(-1,1),(1,-1),(-1,-1))):
  x=f+a;y=r+b
  if 0<=x<8 and 0<=y<8:NB[i][d]=y*4+(x-(y&1))//2
MV=[];KV=[]
for i in range(32):
 r=i//4;f=(i%4)*2+(r&1);c=6 if f in(3,4) else 0
 MV.append(6*r+c+(8 if r==0 else 0));KV.append(c)
MP=bytes.maketrans(b'.bBwW',b'\0\1\2\3\4')
DR=[0,(0,1),(0,1,2,3),(2,3),(0,1,2,3)]
INF=1000000;CAP=30000;TT={};NC=[0];KL=[[0,0]for _ in range(16)]
class AB(Exception):pass
def parse(p):return list(p.split()[0].encode().translate(MP))
def nm(i):return F[(i%4)*2+((i//4)&1)]+str(i//4+1)
def ms(m):return ''.join(map(nm,(m[0],)+m[1]))

def jp(b,s,side,st,pa,ca,out):
 p=b[s];mv=False
 for d in DR[p]:
  m=NB[s][d]
  if m<0:continue
  q=b[m]
  if q and((q>2)==(side==0)):
   l=NB[m][d]
   if l>=0 and b[l]==0:
    mv=True;v=b[m];b[m]=0;b[s]=0;b[l]=p
    if(p==1 and l//4==7)or(p==3 and l//4==0):out.append((st,pa+(l,),ca+(m,)))
    else:jp(b,l,side,st,pa+(l,),ca+(m,),out)
    b[m]=v;b[s]=p;b[l]=0
 if not mv and ca:out.append((st,pa,ca))
def gen(b,side):
 out=[]
 for s,p in enumerate(b):
  if p and((p<3)==(side==0)):jp(b,s,side,s,(),(),out)
 if out:return out
 for s,p in enumerate(b):
  if p and((p<3)==(side==0)):
   for d in DR[p]:
    m=NB[s][d]
    if m>=0 and b[m]==0:out.append((s,(m,),()))
 return out
def ap(b,m):
 c=b[:];s=m[0];p=c[s];c[s]=0
 for q in m[2]:c[q]=0
 l=m[1][-1];c[l]=p
 if p==1 and l//4==7:c[l]=2
 elif p==3 and l//4==0:c[l]=4
 return c
def ev(b,side):
 s=0;n=0
 for i,p in enumerate(b):
  if p:n+=1
  if p==1:s+=100+MV[i]
  elif p==2:s+=300+KV[i]
  elif p==3:s-=100+MV[31-i]
  elif p==4:s-=300+KV[31-i]
 s+=s*(24-n)//24
 return s if side==0 else -s
def qs(b,side,al,be,qd):
 NC[0]+=1
 if NC[0]>CAP:raise AB
 m=gen(b,side)
 if not m:return -99999
 c=[x for x in m if x[2]]
 if not c or qd<=0:return ev(b,side)
 bs=-INF
 for x in c:
  v=-qs(ap(b,x),1-side,-be,-al,qd-1)
  if v>bs:bs=v
  if v>al:al=v
  if al>=be:break
 return bs
def sr(b,side,d,al,be,pl):
 NC[0]+=1
 if NC[0]>CAP:raise AB
 k=(bytes(b),side);e=TT.get(k)
 if e and e[0]>=d:
  if e[1]==0:return e[2]
  if e[1]==1 and e[2]>=be:return e[2]
  if e[1]==2 and e[2]<=al:return e[2]
 m=gen(b,side)
 if not m:return pl-100000
 if d<=0:return qs(b,side,al,be,16)
 ao=al;bs=-INF;bm=None
 tm=e[3]if e else None
 m.sort(key=lambda x:(0,0)if x==tm else(1,0)if x in KL[pl]else(2,-sum(300 if b[q]%2==0 else 100 for q in x[2]))if x[2]else(3,0))
 for x in m:
  v=-sr(ap(b,x),1-side,d-1,-be,-al,pl+1)
  if v>bs:bs=v;bm=x
  if v>al:al=v
  if al>=be:
   if not x[2]and pl<16:KL[pl][1]=KL[pl][0];KL[pl][0]=x
   break
 fl=0 if bs>ao and bs<be else 1 if bs>=be else 2
 if len(TT)>150000:TT.clear()
 TT[k]=(d,fl,bs,bm)
 return bs
def choose(b,side,legal):
 m=gen(b,side)
 if not m:return legal
 if len(m)==1:return[ms(m[0])]
 rv={};NC[0]=0;best=m[0]
 try:
  for d in range(1,13):
   cu={};ba=-INF
   if rv:m.sort(key=lambda x:-rv.get(x,-INF))
   for i,x in enumerate(m):
    if i:v=-sr(ap(b,x),1-side,d-1,-ba-1,-ba,1)
    else:v=-sr(ap(b,x),1-side,d-1,-INF,INF,1)
    if i and v>ba:v=-sr(ap(b,x),1-side,d-1,-INF,INF,1)
    cu[x]=v
    if v>ba:ba=v;best=x
   rv=cu
   if NC[0]>CAP:break
 except AB:pass
 return[ms(best)]+[ms(x)for x in m if x!=best]
def post(p,body):
 r=urllib.request.Request(U+p,data=json.dumps(body).encode(),headers={"content-type":"application/json"})
 try:
  with urllib.request.urlopen(r)as x:return json.load(x)
 except urllib.error.HTTPError as e:return{"status":"error","code":e.code}
while True:
 g=post("/game",{})
 if g.get("status")=="done":break
 if "status"not in g:break
 while g.get("status")=="your_move":
  b=parse(g["position"]);side=1 if g["position"].split()[1]=="w" else 0
  ok=False
  for mv in choose(b,side,g["legal_moves"]):
   h=post("/move",{"game":g["game"],"move":mv})
   if h.get("status")!="error":g=h;ok=True;break
  if not ok:g=post("/resign",{"game":g["game"]})
 print("game",g.get("game"),g.get("outcome"),g.get("reason"),file=sys.stderr)
