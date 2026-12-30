import json,re,subprocess,math,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
W,H,FPS=1080,1920,30
L=json.load(open("lineas.json"))
FD="/usr/share/fonts/opentype/inter/"
fB=lambda s:ImageFont.truetype(FD+"Inter-ExtraBold.otf",s); fM=lambda s:ImageFont.truetype(FD+"Inter-SemiBold.otf",s)
# imagen, zoom ini->fin, foco (x,y) ini->fin, efectos
ESC=[("noche",1.00,1.16,(.5,.42),(.5,.46),"fuego"),("reactor86",1.18,1.03,(.5,.62),(.5,.45),"humo fuego"),("planta",1.02,1.18,(.5,.5),(.58,.52),"niebla"),
("manana",1.04,1.17,(.5,.55),(.52,.42),""),("buses",1.16,1.02,(.5,.6),(.5,.5),"niebla"),("MAPA",1,1,None,None,""),("casa",1.03,1.17,(.5,.5),(.5,.55),"polvo"),
("abandonada",1.02,1.2,(.5,.5),(.5,.52),"niebla"),("piscina",1.17,1.03,(.5,.6),(.5,.5),""),("piscina",1.05,1.22,(.5,.5),(.5,.66),""),("viva",1.14,1.0,(.5,.45),(.5,.5),"")]
def pcm(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-af","silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-2","-ar","48000","-ac","1","-f","s16le","-"],capture_output=True)
    return np.frombuffer(r.stdout,"<i2").astype(np.float32)/32768
def silencios(x):
    n=480;e=np.sqrt(np.convolve(x**2,np.ones(n)/n,"same"))[::n];q=e<10**(-34/20);o=[];i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]:j+=1
            if (j-i)*.01>=.12 and i>5 and j<len(q)-5:o.append((i*.01,j*.01))
            i=j
        else:i+=1
    return o
def peso(w):return len(re.sub(r"\W","",w))+1.2+(2 if w.endswith(",") else 0)
def tiempos(t,x):
    d=len(x)/48000;fr=re.findall(r"[^.?!:]+[.?!:]+",t);fr=[f.strip() for f in fr];k=len(fr)-1
    s=sorted(sorted(silencios(x),key=lambda a:a[0]-a[1])[:k]) if k else []
    if len(s)==k: B=list(zip([0]+[b for _,b in s],[a for a,_ in s]+[d]))
    else:
        c=np.cumsum([0]+[sum(map(peso,f.split())) for f in fr]);B=[(c[i]/c[-1]*d,c[i+1]/c[-1]*d) for i in range(len(fr))]
    o=[]
    for f,(a,b) in zip(fr,B):
        ws=f.split();c=np.cumsum([0]+[peso(w) for w in ws]);o.append([(w,a+c[i]/c[-1]*(b-a),a+c[i+1]/c[-1]*(b-a)) for i,w in enumerate(ws)])
    return o
def pista(f):
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-af","highpass=f=65,acompressor=threshold=-20dB:ratio=2.2:attack=8:release=140,loudnorm=I=-16:TP=-2","-ar","48000","-ac","1","-f","s16le","-"],capture_output=True)
    return np.frombuffer(r.stdout,"<i2").astype(np.float32)/32768
def plan():
    X={q:pista(q+".mp3") for q in "NH"};R=json.load(open("palabras.json"));t=.2;P=[];A=[]
    for i,(s,tx) in enumerate(L):
        ini,fin=R[str(i)];x=X[s];prev=max([v[1] for k,v in R.items() if L[int(k)][0]==s and v[1]<=ini[0]],default=0);sig=min([v[0][0] for k,v in R.items() if L[int(k)][0]==s and v[0][0]>=fin],default=len(x)/48000)
        a0=max(0,ini[0]-min(.25,(ini[0]-prev)/2));b0=min(len(x)/48000,fin+min(.45,(sig-fin)*.6))
        y=x[int(a0*48000):int(b0*48000)].copy();n=480;e=np.array([np.sqrt((y[k:k+n]**2).mean()+1e-12) for k in range(0,len(y),n)]);v=np.where(e>.012)[0];p0=max(0,v[0]-3)*n;p1=min(len(y),(v[-1]+6)*n)
        off=a0+p0/48000;y=y[p0:p1];z=int(.012*48000);y[:z]*=np.linspace(0,1,z);y[-z:]*=np.linspace(1,0,z)
        ws=[(w,max(0,c-off),max(0,(ini[k+1] if k+1<len(ini) else fin)-off)) for k,(w,c) in enumerate(zip(tx.split(),ini))]
        fr=[[]]
        for w in ws:
            fr[-1].append(w)
            if w[0][-1] in ".?:":fr.append([])
        d=len(y)/48000;g={0:.4,7:.45,8:.3,10:1.5}.get(i,.2);P.append(dict(i=i,s=s,v0=t,d=d,frases=[f for f in fr if f]));A.append((t,y));print(i,s,"corte",round(off,2),round(off+d,2),"texto",ini[0],fin);t+=d+g
    for k,p in enumerate(P):p["a"]=0 if k==0 else P[k-1]["fin"];p["fin"]=t if k==len(P)-1 else P[k+1]["v0"]-.08
    T=t;m=np.zeros(int(T*48000)+4800,np.float32)
    for a,x in A:
        q=int(a*48000);m[q:q+len(x)]+=x[:len(m)-q]
    (np.clip(m,-1,1)*32767).astype("<i2").tofile("voz.raw")
    for p in P:
        c=[];ww=[w for f in p["frases"] for w in f];k=0
        for g in json.load(open("subt.json"))[str(p["i"])].split("|"):
            n=len(g.split());assert " ".join(w[0] for w in ww[k:k+n])==g,(p["i"],g);c.append(ww[k:k+n]);k+=n
        assert k==len(ww)
        p["cap"]=[[" ".join(z[0] for z in g),p["v0"]+g[0][1],p["v0"]+g[-1][2]] for g in c]
        for a,b in zip(p["cap"],p["cap"][1:]):a[2]=b[1]
        p["cap"][-1][2]+=.15;p["pal"]=[[w,p["v0"]+a] for f in p["frases"] for w,a,_ in f]
    json.dump(dict(T=T,P=P),open("plan.json","w"),ensure_ascii=False);return T,P
def ruido(w,h,sem,esc):
    r=np.random.default_rng(sem);o=np.zeros((h,w),np.float32);a=1
    for k in esc:
        q=Image.fromarray((r.random((h//k+3,w//k+3))*255).astype("uint8")).resize((w,h),Image.BICUBIC);o+=a*np.asarray(q,np.float32)/255;a*=.55
    o-=o.min();return o/o.max()
G={}
def base(n):
    if n not in G:G[n]=Image.open(f"img/{n}.jpg").convert("RGB").resize((1620,2902),Image.LANCZOS)
    return G[n]
def fx():
    if "vin" not in G:
        y,x=np.mgrid[0:H,0:W];r=np.hypot((x-W/2)/(W*.75),(y-H/2)/(H*.66));v=1-np.clip(r-.45,0,1)**1.5*.75
        v*=1-.30*np.exp(-((y-1370)/170.)**2);G["vin"]=v[...,None].astype(np.float32)
        n=ruido(1620,960,3,(320,160,80,40));G["hum"]=np.clip((n-.42)*2.2,0,1)
        r=np.random.default_rng(1);G["gr"]=[r.normal(0,4,(H//2,W//2,1)).astype(np.float32).repeat(2,0).repeat(2,1) for _ in range(5)]
        r=np.random.default_rng(5);G["par"]=r.random((70,5))
def texto(d,xy,t,f,c,an="mm",st=7):d.text(xy,t,font=f,fill=c,anchor=an,stroke_width=st,stroke_fill=(0,0,0,235))
def mapa(p,t):
    
    if "bgm" not in G:
        b=base("noche").crop((0,1560,1100,2360)).resize((2640,1920),Image.LANCZOS).crop((300,0,1380,1920)).filter(ImageFilter.GaussianBlur(5));G["bgm"]=Image.blend(b,Image.new("RGB",(W,H),(6,13,18)),.66)
    im=G["bgm"].copy();d=ImageDraw.Draw(im,"RGBA");cx,cy,R=610,850,425
    for k in range(0,W,90):d.line((k,0,k,H),fill=(90,140,150,20))
    for k in range(0,H,90):d.line((0,k,W,k),fill=(90,140,150,20))
    u=min(1,max(0,(t-p["a"])/1.7));u=1-(1-u)**3;r=R*u
    capa=Image.new("RGBA",(W,H));q=ImageDraw.Draw(capa);q.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(214,60,40,62),outline=(255,98,66,255),width=5)
    s=((t*.7)%1)*R*u;q.ellipse((cx-s,cy-s,cx+s,cy+s),outline=(255,120,80,int(110*(1-s/max(R,1)))),width=3);im.paste(capa,(0,0),capa)
    d.text((540,300),"RADIO DE 30 KILÓMETROS",font=fB(50),fill=(255,255,255),anchor="mm");d.text((540,358),"medidos desde el centro nuclear La Reina",font=fM(31),fill=(176,196,200),anchor="mm")
    k=R/30;pt=[("Plaza de Armas",-11.2,-1.2,"Plaza"),("Maipú",-21.2,-9.4,"Maipú"),("Puente Alto",-4.3,-20.5,"Puente"),("San Bernardo",-15.8,-18.4,"San"),("Aeropuerto",-23.8,3.7,"aeropuerto")]
    tw=dict((w.strip(".,"),a) for w,a in p["pal"])
    d.ellipse((cx-13,cy-13,cx+13,cy+13),fill=(255,214,92));d.text((cx+22,cy-34),"La Reina",font=fB(40),fill=(255,214,92),anchor="lm",stroke_width=4,stroke_fill=(9,17,22))
    for n,x,y,w in pt:
        a=min(1,max(0,(t-tw.get(w,p["a"]+3)+.05)/.22))
        if a<=0:continue
        X,Y=cx+x*k,cy-y*k;z=9+9*(1-a);d.ellipse((X-z,Y-z,X+z,Y+z),fill=(255,255,255,int(255*a)))
        ox,oy,an={"Plaza de Armas":(0,40,"mm"),"Maipú":(0,-36,"mm"),"Puente Alto":(22,0,"lm"),"San Bernardo":(0,40,"mm"),"Aeropuerto":(18,-36,"mm")}[n];d.text((X+ox,Y+oy),n,font=fB(38),fill=(255,255,255,int(255*a)),anchor=an,stroke_width=4,stroke_fill=(9,17,22,int(255*a)))
    return np.asarray(im,np.float32)
def cuadro(p,t,n):
    fx();nom,z0,z1,f0,f1,ef=ESC[p["i"]];u=(t-p["a"])/(p["fin"]-p["a"]);u=min(1,max(0,u))
    if nom=="MAPA":a=mapa(p,t)
    else:
        b=base(nom);z=(z0+(z1-z0)*u)*1.02;w=1620/z;h=w*H/W;hx,hy=1620,2902
        cx=(f0[0]+(f1[0]-f0[0])*u)*hx+2.6*math.sin(t*1.7)+1.4*math.sin(t*3.1);cy=(f0[1]+(f1[1]-f0[1])*u)*hy+2.6*math.sin(t*1.3+1)+1.2*math.sin(t*2.7)
        x=min(max(cx-w/2,0),hx-w);y=min(max(cy-h/2,0),hy-h);a=np.asarray(b.transform((W,H),Image.AFFINE,(w/W,0,x,0,h/H,y),Image.BICUBIC),np.float32)
        if "fuego" in ef:
            m=np.clip((a[...,0]-a[...,2]-55)/110,0,1)[...,None];fl=.13*math.sin(t*11)+.09*math.sin(t*17.3+1)+.06*math.sin(t*29);a=a*(1+m*fl)
        if "humo" in ef or "niebla" in ef:
            hu=G["hum"];s=int(t*34)%540;c=np.asarray(Image.fromarray((hu[:,s:s+1080]*255).astype("uint8")).resize((W,H),Image.BILINEAR),np.float32)/255
            yy=np.linspace(0,1,H)[:,None];c=c*(np.clip((yy-.25)*1.6,0,1) if "niebla" in ef else np.clip(1.1-yy*1.3,0,1));c=c[...,None]*(.30 if "niebla" in ef else .26);a=a*(1-c)+np.array([176,190,194],np.float32)*c*(1 if "niebla" in ef else .8)
    if "fuego" in ef or "polvo" in ef:
        cp=Image.new("L",(W//2,H//2));q=ImageDraw.Draw(cp)
        for r0,r1,r2,r3,r4 in G["par"]:
            v=.05+.10*r2 if "fuego" in ef else .008+.02*r2;yy=((r1-t*v)%1)*H/2;xx=((r0+.02*math.sin(t*(.6+r3)+r4*6))%1)*W/2;s=.7+1.3*r3;q.ellipse((xx-s,yy-s,xx+s,yy+s),fill=int((120+120*r4)*(.6+.4*math.sin(t*(3+4*r3)+r0*9))))
        e=np.asarray(cp.filter(ImageFilter.GaussianBlur(.8)).resize((W,H),Image.BILINEAR),np.float32)[...,None]/255;a=a+e*(np.array([255,140,50]) if "fuego" in ef else np.array([190,200,205]))*(.75 if "fuego" in ef else .5)
    a=a*(G["vin"] if nom!="MAPA" else 1)+G["gr"][n%5]
    dt=t-p["a"]
    if p["i"] and dt<.17:a=a+(1-dt/.17)*(70 if p["i"] in(1,5) else 26)
    im=Image.fromarray(np.clip(a,0,255).astype("uint8"));d=ImageDraw.Draw(im,"RGBA")
    et="IMAGEN REFERENCIAL · IA" if p["i"]>=8 else "RECREACIÓN CON IA" if p["i"]==1 else "RECREACIÓN CON IA · HIPOTÉTICO";z=d.textlength(et,font=fM(26))/2+26
    d.rounded_rectangle((540-z,148,540+z,200),26,fill=(0,0,0,135));d.text((540,174),et,font=fM(26),fill=(255,255,255,235),anchor="mm")
    if p["i"]==1:texto(d,(540,300),"CHERNÓBIL, 1986",fB(58),(255,214,92))
    if p["i"]==8 and dt>1.0:texto(d,(540,300),"DATO REAL",fB(62),(255,214,92))
    for c,x0,x1 in p["cap"]:
        if x0<=t<x1:
            e=min(1,(t-x0)/.09);s=int(82*(.86+.14*e));f=fB(s);ls=[c]
            if d.textlength(c,font=f)>940:
                ws=c.split();k=min(range(1,len(ws)),key=lambda k:abs(len(" ".join(ws[:k]))-len(" ".join(ws[k:]))));ls=[" ".join(ws[:k])," ".join(ws[k:])]
            for j,l in enumerate(ls):texto(d,(540,1370+(j-(len(ls)-1)/2)*96),l,f,(255,255,255) if p["s"]=="N" else (255,214,92),st=8)
    if p["i"]==10 and p["fin"]-t<1.5:texto(d,(540,1000),"CÓDIGO ENIGMA CHILE",fB(66),(255,255,255,int(255*min(1,(1.5-(p["fin"]-t))/.3))),st=6)
    return im
def tramo(a):
    k,f0,f1,P=a;pr=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-threads","1",f"seg/{k:02d}.mp4"],stdin=subprocess.PIPE)
    for n in range(f0,f1):
        t=n/FPS;p=next((q for q in P if q["a"]<=t<q["fin"]),P[-1]);pr.stdin.write(cuadro(p,t,n).tobytes())
    pr.stdin.close();pr.wait();return k
if __name__=="__main__":
    if sys.argv[1]=="plan":
        T,P=plan();print(round(T,2));[print(p["i"],p["s"],round(p["a"],2),round(p["fin"],2),[c[0] for c in p["cap"]]) for p in P]
    elif sys.argv[1]=="foto":
        P=json.load(open("plan.json"))["P"];os.makedirs("fotos",exist_ok=True)
        for s in sys.argv[2:]:
            t=float(s);p=next(q for q in P if q["a"]<=t<q["fin"]);cuadro(p,t,int(t*30)).save(f"fotos/{s}.jpg",quality=88)
    else:
        D=json.load(open("plan.json"));N=int(D["T"]*FPS);os.makedirs("seg",exist_ok=True);K=16;c=[N*i//K for i in range(K+1)]
        with Pool(4) as po:
            for k in po.imap_unordered(tramo,[(i,c[i],c[i+1],D["P"]) for i in range(K)]):print("tramo",k,flush=True)
        open("seg/l.txt","w").write("".join(f"file '{i:02d}.mp4'\n" for i in range(K)))
