import json,os,http.client
from urllib.parse import urlparse
U=urlparse(os.environ["MAKEFUN_ENV_URL"])
def nc():return http.client.HTTPConnection(U.hostname,U.port or 80)
C=nc()
def post(p,b):
 global C
 d=json.dumps(b).encode()
 for _ in range(3):
  try:
   C.request("POST",p,d);r=C.getresponse();t=r.read()
   if r.status!=200:raise RuntimeError(t.decode()[:99])
   return json.loads(t)
  except (http.client.HTTPException,OSError):
   C=nc()
 raise RuntimeError(p)
ST=[]
for p in range(64):
 r,f=p>>3,p&7;s=[]
 for dr,df in ((1,-1),(1,1),(-1,-1),(-1,1)):
  r2,f2=r+dr,f+df
  s.append(r2*8+f2 if 0<=r2<8 and 0<=f2<8 else -1)
 ST.append(tuple(s))
BM=[100+7*(p>>3)+6*(p<8) for p in range(64)]
WM=[100+7*(7-(p>>3))+6*(p>=56) for p in range(64)]
def jmps(b,p,me,path,out):
 c=b[p];foe="bw"[me=="b"]
 ds=(0,1) if c=="b" else (2,3) if c=="w" else (0,1,2,3)
 ex=False
 for di in ds:
  q=ST[p][di]
  if q<0:continue
  t=ST[q][di]
  if t>=0 and b[q].lower()==foe and b[t]==".":
   ex=True
   nb=list(b);nb[p]=".";nb[q]=".";nb[t]=c
   if (c=="b" and t>=56) or (c=="w" and t<8):
    nb[t]=c.upper();out.append(("".join(nb),path+(t,)))
   else:jmps("".join(nb),t,me,path+(t,),out)
 if not ex and len(path)>1:out.append((b,path))
def mv(b,p,q,c):
 nb=list(b);nb[p]=".";nb[q]=c.upper() if (c=="b" and q>=56) or (c=="w" and q<8) else c
 return "".join(nb)
def gen(b,me):
 caps=[];qui=[]
 for p,c in enumerate(b):
  if c.lower()!=me:continue
  ds=(0,1) if c=="b" else (2,3) if c=="w" else (0,1,2,3)
  jmps(b,p,me,(p,),caps)
  for di in ds:
   q=ST[p][di]
   if q>=0 and b[q]==".":qui.append((p,q,c))
 if caps:return caps,1
 return [(mv(b,p,q,c),[p,q]) for p,q,c in qui],0
def ev(b,me):
 s=0
 for p,c in enumerate(b):
  if c=="b":s+=BM[p]
  elif c=="B":s+=300
  elif c=="w":s-=WM[p]
  elif c=="W":s-=300
 return s if me=="b" else -s
LIM=12000
N=[0]
TT={}
class ABORT(Exception):pass
def qs(b,me,a,be,pl):
 N[0]+=1
 if N[0]>LIM:raise ABORT
 s=ev(b,me)
 if s>=be:return be
 if s>a:a=s
 ms,cp=gen(b,me)
 if not ms:return -9999+pl
 if not cp:return a
 ms.sort(key=lambda m:-len(m[1]))
 foe="bw"[me=="b"]
 for nb,pa in ms:
  v=-qs(nb,foe,-be,-a,pl+1)
  if v>a:a=v
  if a>=be:return be
 return a
def ab(b,me,d,a,be,pl):
 N[0]+=1
 if N[0]>LIM:raise ABORT
 if d<=0:return qs(b,me,a,be,pl)
 foe="bw"[me=="b"]
 k=(b,me);e=TT.get(k);bp=None
 if e and e[0]>=d:
  _,v,fl,bp=e
  if fl==0:return v
  if fl==1 and v>a:a=v
  elif fl==2 and v<be:be=v
  if a>=be:return v
 ms,cp=gen(b,me)
 if not ms:return -9999+pl
 ms.sort(key=lambda m:(m[1]==bp,type(m[1])==tuple,len(m[1])),reverse=True)
 a0=a;best=-10**9;bestp=ms[0][1]
 for nb,pa in ms:
  v=-ab(nb,foe,d-1,-be,-a,pl+1)
  if v>best:best=v;bestp=pa
  if v>a:a=v
  if a>=be:break
 fl=0 if best>a0 and best<be else 1 if best>=be else 2
 if len(TT)>120000:TT.clear()
 TT[k]=(d,best,fl,bestp)
 return best
def sstr(pa):
 return "".join(chr(97+(p&7))+str((p>>3)+1) for p in pa)
def choose(b,me,legal):
 ms,cp=gen(b,me)
 if not ms:return legal[0] if legal else ""
 if len(ms)==1:return sstr(ms[0][1])
 N[0]=0;best=ms[0][1];bo=ms[:]
 try:
  for d in range(1,13):
   sc=[]
   a=-10**9
   for nb,pa in bo:
    v=-ab(nb,"bw"[me=="b"],d-1,-10**9,-a,1)
    sc.append((v,nb,pa))
    if v>a:a=v
   sc.sort(key=lambda x:-x[0])
   best=sc[0][2];bo=[(v[1],v[2]) for v in sc]
 except ABORT:pass
 return sstr(best)
def parse(pos):
 f=pos.split();b=["."]*64
 for i,ch in enumerate(f[0]):
  r=i//4;fl=(i%4)*2+(r&1)
  b[r*8+fl]=ch
 return "".join(b),f[1]
def main():
 while True:
  g=post("/game",{})
  if g.get("status")=="done":break
  while g.get("status")=="your_move":
   pos=g["position"]
   b,me=parse(pos)
   mv=choose(b,me,g.get("legal_moves") or [])
   try:g=post("/move",{"game":g["game"],"move":mv})
   except Exception:
    try:g=post("/game",{})
    except Exception:break
    if g.get("position")==pos:
     try:g=post("/move",{"game":g["game"],"move":g["legal_moves"][0]})
     except Exception:
      try:post("/resign",{"game":g["game"]})
      except:pass
      break
if __name__=="__main__":main()
