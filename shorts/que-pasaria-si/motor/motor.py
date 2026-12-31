"""Motor de montaje de los shorts. Uso: motor.py plan | foto t1 t2 ... | render | audio
Lee short.json y espera img/<nombre>.jpg, las pistas de voz (N.mp3, H.mp3, ...) y musica.wav."""
import json,subprocess,math,sys,os
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from multiprocessing import Pool
W,H,FPS=1080,1920,30
D=json.load(open("short.json"));L=D["lineas"]
FD="/usr/share/fonts/opentype/inter/"
_f={}
def F(s,b=True):
    if (s,b) not in _f:_f[s,b]=ImageFont.truetype(FD+("Inter-ExtraBold.otf" if b else "Inter-SemiBold.otf"),s)
    return _f[s,b]
AMA=(255,214,92);G={}
def nivel(*ent):
    r=subprocess.run(["ffmpeg","-hide_banner",*ent,"-af","loudnorm=print_format=json","-f","null","-"],capture_output=True,text=True).stderr;q=json.loads(r[r.rindex("{"):r.rindex("}")+1]);return float(q["input_i"]),float(q["input_tp"])
def pista(f):
    """La voz tal como sale de ElevenLabs: sin filtros, compresion ni cambio de velocidad."""
    r=subprocess.run(["ffmpeg","-v","error","-i",f,"-ar","48000","-ac","1","-f","f32le","-"],capture_output=True);return np.frombuffer(r.stdout,np.float32)
def plan():
    X={l[1]:pista(l[1]+".mp3") for l in L};N={k:nivel("-i",k+".mp3") for k in X};M=min(i-1.5-tp for i,tp in N.values());X={k:x*10**((M-N[k][0])/20) for k,x in X.items()};print("voces a",round(M,1),"LUFS; ganancia dB",{k:round(M-N[k][0],1) for k in N});t=.2;P=[];A=[]
    for i,(s,pi,sub,ini,fin) in enumerate(L):
        x=X[pi];dur=len(x)/48000;prev=max([l[4] for l in L if l[1]==pi and l[4]<=ini[0]],default=0);sig=min([l[3][0] for l in L if l[1]==pi and l[3][0]>=fin],default=dur+1)
        a0=max(0,ini[0]-min(.25,(ini[0]-prev)/2));b0=min(dur,fin+min(.45,(sig-fin)*.6))
        y=x[int(a0*48000):int(b0*48000)].copy();n=480;e=np.array([np.sqrt((y[k:k+n]**2).mean()+1e-12) for k in range(0,len(y),n)]);v=np.where(e>.005)[0];p0=max(0,v[0]-3)*n;p1=min(len(y),(v[-1]+6)*n)
        off=a0+p0/48000;y=y[p0:p1];z=576;y[:z]*=np.linspace(0,1,z);y[-z:]*=np.linspace(1,0,z);d=len(y)/48000
        w0=[t+max(0,c-off) for c in ini]+[t+fin-off];cap=[];k=0
        for g in sub.split("|"):
            m=len(g.split());cap.append([g,w0[k],w0[k+m]]);k+=m
        assert k==len(ini),i
        cap[-1][2]=t+d+.15;P.append(dict(i=i,s=s,v0=t,d=d,cap=cap,pal=w0));A.append((t,y));print(i,s,"corte",round(off,2),round(off+d,2),"texto",round(ini[0],2),round(fin,2));t+=d+D["pausas"].get(str(i),.2)
    for k,p in enumerate(P):p["a"]=0 if k==0 else P[k-1]["fin"];p["fin"]=t if k==len(P)-1 else P[k+1]["v0"]-.08
    for p in P:
        q=[dict(tm=s,a=p["a"] if s[0]==0 else p["pal"][s[0]]-.01) for s in D["tomas"][str(p["i"])]]
        for u,v in zip(q,q[1:]+[dict(a=p["fin"])]):u["b"]=v["a"]
        p["tomas"]=q
    m=np.zeros(int(t*48000)+4800,np.float32)
    for a,x in A:
        q=int(a*48000);m[q:q+len(x)]+=x[:len(m)-q]
    (np.clip(m,-1,1)*32767).astype("<i2").tofile("voz.raw");json.dump(dict(T=t,P=P),open("plan.json","w"),ensure_ascii=False);return t,P
def base(n):
    if n not in G:G[n]=Image.open(f"img/{n}.jpg").convert("RGB").resize((1620,2902),Image.LANCZOS)
    return G[n]
def fx():
    if "vin" in G:return
    y,x=np.mgrid[0:H,0:W];r=np.hypot((x-W/2)/(W*.75),(y-H/2)/(H*.66));v=1-np.clip(r-.45,0,1)**1.5*.75;v*=1-.30*np.exp(-((y-1370)/170.)**2);G["vin"]=v[...,None].astype(np.float32)
    r=np.random.default_rng(3);o=np.zeros((960,1620),np.float32);a=1
    for k in (320,160,80,40):
        o+=a*np.asarray(Image.fromarray((r.random((960//k+3,1620//k+3))*255).astype("uint8")).resize((1620,960),Image.BICUBIC),np.float32)/255;a*=.55
    o-=o.min();G["hum"]=np.clip((o/o.max()-.42)*2.2,0,1)
    r=np.random.default_rng(1);G["gr"]=[r.normal(0,4,(H//2,W//2,1)).astype(np.float32).repeat(2,0).repeat(2,1) for _ in range(5)];G["par"]=np.random.default_rng(5).random((70,5))
    G["llu"]=[]
    for sem,n,l,an,op in ((11,900,46,1,70),(12,330,110,2,105)):
        r=np.random.default_rng(sem);im=Image.new("L",(W,H));d=ImageDraw.Draw(im)
        for x,y,q in r.random((n,3)):
            x*=W;y*=H;m=l*(.6+.8*q)
            for dx in (-W,0,W):
                for dy in (-H,0,H):d.line((x+dx,y+dy,x+dx-m*.22,y+dy+m),fill=int(op*(.5+.5*q)),width=an)
        G["llu"].append(np.asarray(im.filter(ImageFilter.GaussianBlur(.7*an)),np.float32)[...,None]/255)
def texto(d,xy,t,f,c,an="mm",st=7):d.text(xy,t,font=f,fill=c,anchor=an,stroke_width=st,stroke_fill=(0,0,0,235))
def barras(p,t):
    B=D["barras"]
    if "bgb" not in G:G["bgb"]=Image.blend(base(B["fondo"]).resize((1080,1935)).crop((0,0,W,H)).filter(ImageFilter.GaussianBlur(9)),Image.new("RGB",(W,H),(6,14,20)),.62)
    im=G["bgb"].copy();d=ImageDraw.Draw(im,"RGBA");d.text((540,330),B["titulo"],font=F(64 if len(B["titulo"])<20 else 52),fill=(255,255,255),anchor="mm");mx=max(f[2] for f in B["filas"]);y0,al=1090,560;tres=len(B["filas"])==3;aw=95 if tres else 120
    if "nota" in B:d.text((540,395),B["nota"],font=F(32,False),fill=(214,222,226),anchor="mm")
    for k,(n,sb,v,un,w) in enumerate(B["filas"]):
        u=min(1,max(0,(t-p["pal"][w])/.9));u=1-(1-u)**3;x=205+k*335 if tres else 300+k*480;h=al*v/mx*u;col=(92,176,214) if k==0 else AMA
        if t<p["pal"][w]-.05:continue
        d.rectangle((x-aw,y0-al,x+aw,y0),fill=(255,255,255,16));d.rectangle((x-aw,y0-max(h,3),x+aw,y0),fill=col+(235,));d.text((x,y0-h-48),(f"{round(v*u):,}".replace(",",".")+" "+un).strip(),font=F(62),fill=(255,255,255),anchor="mm",stroke_width=5,stroke_fill=(6,14,20))
        d.text((x,y0+48),n,font=F(36 if tres else 42),fill=(255,255,255),anchor="mm");d.text((x,y0+98),sb,font=F(28,False),fill=(196,212,218),anchor="mm")
    return np.asarray(im,np.float32)
def mapa(p,t):
    """Circulo de distancia sobre un mapa simple. Cada punto: [nombre, km este, km norte, palabra en que aparece, dx, dy, ancla]."""
    M=D["mapa"]
    if "bgm" not in G:
        b=base(M["fondo"]).crop((0,1560,1100,2360)).resize((2640,1920),Image.LANCZOS).crop((300,0,1380,1920)).filter(ImageFilter.GaussianBlur(5));G["bgm"]=Image.blend(b,Image.new("RGB",(W,H),(6,13,18)),.66)
    im=G["bgm"].copy();d=ImageDraw.Draw(im,"RGBA");cx,cy,R=610,850,425
    for k in range(0,W,90):d.line((k,0,k,H),fill=(90,140,150,20))
    for k in range(0,H,90):d.line((0,k,W,k),fill=(90,140,150,20))
    u=min(1,max(0,(t-p["a"])/1.7));u=1-(1-u)**3;q=R*u;capa=Image.new("RGBA",(W,H));c=ImageDraw.Draw(capa);c.ellipse((cx-q,cy-q,cx+q,cy+q),fill=(214,60,40,62),outline=(255,98,66,255),width=5)
    s=((t*.7)%1)*q;c.ellipse((cx-s,cy-s,cx+s,cy+s),outline=(255,120,80,int(110*(1-s/R))),width=3);im.paste(capa,(0,0),capa)
    d.text((540,300),M["titulo"],font=F(50),fill=(255,255,255),anchor="mm");d.text((540,358),M["sub"],font=F(31,False),fill=(176,196,200),anchor="mm");k=R/M["km"]
    d.ellipse((cx-13,cy-13,cx+13,cy+13),fill=AMA);d.text((cx+22,cy-34),M["centro"],font=F(40),fill=AMA,anchor="lm",stroke_width=4,stroke_fill=(9,17,22))
    for n,x,y,w,ox,oy,an in M["puntos"]:
        a=min(1,max(0,(t-p["pal"][w]+.05)/.22))
        if a<=0:continue
        X,Y=cx+x*k,cy-y*k;z=9+9*(1-a);d.ellipse((X-z,Y-z,X+z,Y+z),fill=(255,255,255,int(255*a)));d.text((X+ox,Y+oy),n,font=F(38),fill=(255,255,255,int(255*a)),anchor=an,stroke_width=4,stroke_fill=(9,17,22,int(255*a)))
    return np.asarray(im,np.float32)
def energia(p,t):
    """Dos sismos a escala: el area es la energia. "radios" [chico, grande]: cada grado de magnitud multiplica el area por 31,6."""
    E=D["energia"];r0,r1=E.get("radios",[2,2000]);z0=max(34,r0+16)
    if "bge" not in G:G["bge"]=Image.blend(base(E["fondo"]).resize((1080,1935)).crop((0,0,W,H)).filter(ImageFilter.GaussianBlur(10)),Image.new("RGB",(W,H),(5,12,18)),.74)
    im=G["bge"].copy();d=ImageDraw.Draw(im,"RGBA");cx,cy=540,820;u=min(1,max(0,(t-p["pal"][E["circulo"][2]])/.75));u=u*u*(3-2*u)
    if u>0:d.ellipse((cx-r1*u,cy-r1*u,cx+r1*u,cy+r1*u),fill=(176,48,28),outline=(255,120,72),width=8)
    a=min(1,max(0,(t-p["pal"][E["punto"][2]]+.05)/.25));q=int(255*a)
    if a>0:
        d.ellipse((cx-r0,cy-r0,cx+r0,cy+r0),fill=(255,255,255,q));z=z0+90*(1-a);d.ellipse((cx-z,cy-z,cx+z,cy+z),outline=(255,255,255,int(q*.8)),width=3);d.line((cx,cy+40,cx,cy+92),fill=(255,255,255,int(q*.8)),width=3)
        d.text((cx,cy+128),E["punto"][0],font=F(46),fill=(255,255,255,q),anchor="mm");d.text((cx,cy+180),E["punto"][1],font=F(34,False),fill=(222,230,234,q),anchor="mm")
    if u>.6:
        q=int(255*(u-.6)/.4);Y=E.get("y",470);d.text((540,Y),E["circulo"][0],font=F(76),fill=(255,255,255,q),anchor="mm");d.text((540,Y+75),E["circulo"][1],font=F(42,False),fill=(255,232,220,q),anchor="mm")
    d.text((540,330),E["titulo"],font=F(52),fill=(255,255,255),anchor="mm");d.text((540,E.get("ynota",1160)),E["nota"],font=F(30,False),fill=(214,222,226) if u<.6 else (255,226,214),anchor="mm")
    return np.asarray(im,np.float32)
def esquema(d,p,t):
    T=D["tapa"];y=T["y"];u=min(1,max(0,(t-p["pal"][T["aire"]])/.7));u=1-(1-u)**3
    if u>0:
        for k in range(46):
            q=1-abs(k-23)/23;d.line((0,y-70+k*3-(1-u)*220,W*u,y-70+k*3-(1-u)*220),fill=(255,176,74,int(205*q*u)),width=3)
        if u>.5:d.text((540,y-4-(1-u)*220),"AIRE TIBIO",font=F(52),fill=(255,255,255,int(255*u)),anchor="mm",stroke_width=6,stroke_fill=(70,36,0,int(235*u)))
    h=min(1,max(0,(t-p["pal"][T["humo"]])/.35))
    if h>0:
        for k in range(7):
            f=((t-p["pal"][T["humo"]])*.75+k*.37)%1;x=120+k*140;yy=y+275-f*165;al=int(235*h*min(1,f*5)*min(1,(1-f)*4))
            d.line((x,yy+62,x,yy+14),fill=(255,255,255,al),width=11);d.polygon([(x-26,yy+20),(x+26,yy+20),(x,yy-18)],fill=(255,255,255,al))
        d.text((540,y+365),"HUMO ENCERRADO",font=F(46),fill=(255,255,255,int(255*h)),anchor="mm",stroke_width=6,stroke_fill=(0,0,0,int(225*h)))
def cuadro(p,t,n):
    fx();s=next((s for s in p["tomas"] if s["a"]<=t<s["b"]),p["tomas"][-1]);tm=s["tm"];nom=tm[1];u=min(1,max(0,(t-s["a"])/(s["b"]-s["a"])));ef=tm[6] if len(tm)>6 else ""
    if nom=="BARRAS":a=barras(p,t)
    elif nom=="MAPA":a=mapa(p,t)
    elif nom=="ENERGIA":a=energia(p,t)
    else:
        z=(tm[2]+(tm[3]-tm[2])*u)*1.02;w=1620/z;h=w*H/W;vb=2.4 if "rayo" in ef else 1
        cx=(tm[4][0]+(tm[5][0]-tm[4][0])*u)*1620+vb*(2.6*math.sin(t*1.7)+1.4*math.sin(t*3.1));cy=(tm[4][1]+(tm[5][1]-tm[4][1])*u)*2902+vb*(2.6*math.sin(t*1.3+1)+1.2*math.sin(t*2.7))
        if "temblor" in ef:
            g=.45 if "leve" in ef else 1;cx+=g*(13*math.sin(t*41)+9*math.sin(t*67+1));cy+=g*(10*math.sin(t*47+2)+8*math.sin(t*73))
        x=min(max(cx-w/2,0),1620-w);y=min(max(cy-h/2,0),2902-h);a=np.asarray(base(nom).transform((W,H),Image.AFFINE,(w/W,0,x,0,h/H,y),Image.BICUBIC),np.float32)
        if "fuego" in ef:
            m=np.clip((a[...,0]-a[...,2]-55)/110,0,1)[...,None];a=a*(1+m*(.13*math.sin(t*11)+.09*math.sin(t*17.3+1)+.06*math.sin(t*29)))
        if "humo" in ef:
            q=int(t*34)%540;c=np.asarray(Image.fromarray((G["hum"][:,q:q+1080]*255).astype("uint8")).resize((W,H),Image.BILINEAR),np.float32)/255;c=(c*np.clip(1.1-np.linspace(0,1,H)[:,None]*1.3,0,1))[...,None]*.26;a=a*(1-c)+np.array([141,152,155],np.float32)*c
        if "niebla" in ef:
            q=int(t*34)%540;c=np.asarray(Image.fromarray((G["hum"][:,q:q+1080]*255).astype("uint8")).resize((W,H),Image.BILINEAR),np.float32)/255;c=(c*np.clip((np.linspace(0,1,H)[:,None]-.25)*1.6,0,1))[...,None]*.28;a=a*(1-c)+np.array([176,190,194],np.float32)*c
        if "smog" in ef:
            col=np.array([166,157,108] if "londres" in ef else [172,162,132],np.float32);fz=.42 if "denso" in ef else .27
            for v,fa,al in ((26,0,1.0),(-41,300,.7)):
                q=int(v*t+fa)%540;c=np.asarray(Image.fromarray((G["hum"][:,q:q+1080]*255).astype("uint8")).resize((W,H),Image.BILINEAR),np.float32)/255;c=c[...,None]*fz*al*(.85+.15*math.sin(t*.7+fa));a=a*(1-c)+col*c
        if "sirena" in ef:
            q=.5+.5*math.sin(2*math.pi*1.15*t);yy,xx=np.mgrid[0:H:8,0:W:8];g=np.exp(-(((xx-540)/520.)**2+((yy-900)/620.)**2));g=np.asarray(Image.fromarray((g*255).astype("uint8")).resize((W,H),Image.BILINEAR),np.float32)[...,None]/255;a=a+g*np.array([120,14,8],np.float32)*q*.75
    if "rayo" in ef:
        q=t-s["a"];b=sum(g*math.exp(-(q-k)*13) for k,g in ((.75,1),(.93,.7),(2.5,.55)) if q>=k);a=a*(1+.75*b)+np.array([22,30,38],np.float32)*b
    if "lluvia" in ef:
        for tx,(vx,vy),g in zip(G["llu"],((-330,1500),(-560,2550)),(.5,.62)):a=a+np.roll(tx,(int(vy*t)%H,int(vx*t)%W),(0,1))*np.array([188,204,214],np.float32)*g
    if "polvo" in ef or "fuego" in ef:
        cp=Image.new("L",(W//2,H//2));q=ImageDraw.Draw(cp)
        for r0,r1,r2,r3,r4 in G["par"]:
            v=.05+.10*r2 if "fuego" in ef else .008+.02*r2;yy=((r1-t*v)%1)*H/2;xx=((r0+.02*math.sin(t*(.6+r3)+r4*6))%1)*W/2;k=.7+1.3*r3;q.ellipse((xx-k,yy-k,xx+k,yy+k),fill=int((120+120*r4)*(.6+.4*math.sin(t*(3+4*r3)+r0*9))))
        a=a+np.asarray(cp.filter(ImageFilter.GaussianBlur(.8)).resize((W,H),Image.BILINEAR),np.float32)[...,None]/255*(np.array([255,140,50])*.75 if "fuego" in ef else np.array([190,200,205])*.4)
    a=a*(G["vin"] if nom not in("BARRAS","MAPA","ENERGIA") else 1)+G["gr"][n%5];dt=t-s["a"]
    if t>.3 and dt<.17:a=a+(1-dt/.17)*(60 if p["i"]==1 and tm[0]==0 else 24)
    im=Image.fromarray(np.clip(a,0,255).astype("uint8"));d=ImageDraw.Draw(im,"RGBA");i=str(p["i"])
    if "tapa" in ef:esquema(d,p,t)
    if "reloj" in ef:
        C=D["cuenta"];k=min(1,max(0,(t-p["pal"][C["desde"]])/(p["pal"][C["hasta"]]-p["pal"][C["desde"]])));q=int(round(C["minutos"]*60*(1-k**1.15)));al=int(255*min(1,max(0,(t-s["a"])/.25)))
        yc=C.get("y",430);d.text((540,yc),f"{q//60:02d}:{q%60:02d}",font=F(190),fill=(255,255,255,al) if k<1 else AMA,anchor="mm",stroke_width=9,stroke_fill=(0,0,0,int(al*.9)));d.text((540,yc+125),C["texto"],font=F(36),fill=(255,255,255,al),anchor="mm",stroke_width=5,stroke_fill=(0,0,0,int(al*.9)))
    et=tm[7] if len(tm)>7 else D["etiquetas"].get(i,"RECREACIÓN CON IA · HIPOTÉTICO")
    if nom=="BARRAS":et=D["barras"].get("etiqueta","COMPARACIÓN CON DATOS REALES")
    if nom=="ENERGIA":et="COMPARACIÓN CON DATOS REALES"
    z=d.textlength(et,font=F(26,False))/2+26;d.rounded_rectangle((540-z,148,540+z,200),26,fill=(0,0,0,150));d.text((540,174),et,font=F(26,False),fill=(255,255,255,235),anchor="mm")
    if i in D["titulos"]:texto(d,(540,300),D["titulos"][i],F(58),AMA)
    for c,x0,x1 in p["cap"]:
        if x0<=t<x1:
            e=min(1,(t-x0)/.09);f=F(int(82*(.86+.14*e)));ls=[c]
            if d.textlength(c,font=f)>960:
                ws=c.split();k=min(range(1,len(ws)),key=lambda k:abs(len(" ".join(ws[:k]))-len(" ".join(ws[k:]))));ls=[" ".join(ws[:k])," ".join(ws[k:])]
            for j,l in enumerate(ls):texto(d,(540,1370+(j-(len(ls)-1)/2)*96),l,f,(255,255,255) if p["s"]=="N" else AMA,st=8)
    if p["i"]==len(L)-1 and p["fin"]-t<1.5:texto(d,(540,1000),"CÓDIGO ENIGMA CHILE",F(66),(255,255,255,int(255*min(1,(1.5-(p["fin"]-t))/.3))),st=6)
    return im
def tramo(a):
    k,f0,f1,P=a;pr=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-threads","1",f"seg/{k:02d}.mp4"],stdin=subprocess.PIPE)
    for n in range(f0,f1):
        t=n/FPS;p=next((q for q in P if q["a"]<=t<q["fin"]),P[-1]);pr.stdin.write(cuadro(p,t,n).tobytes())
    pr.stdin.close();pr.wait();return k
def ambiente(T,P):
    sr=48000;n=int(T*sr)+4800;t=np.arange(n)/sr;R=np.random.default_rng(9);fr=np.fft.rfftfreq(n,1/sr)
    def banda(a,b):
        X=np.fft.rfft(R.standard_normal(n));X*=1/(1+(fr/b)**6)*(1-1/(1+(fr/max(a,1))**4));y=np.fft.irfft(X,n);return y/np.abs(y).max()
    y=np.zeros(n)
    if "calma" in D:
        i0,i1=D["calma"];x0,x1=P[i0]["a"],P[i1]["fin"];e=np.clip((t-x0+.2)/1.2,0,1)*np.clip((x1+.6-t)/1.4,0,1);y+=e*(.34*banda(45,190)*(.7+.3*np.sin(2*np.pi*.11*t))+.05*banda(300,1400))
    i0,i1=D.get("tormenta",[0,0]);x0,x1=P[i0]["a"],P[i1]["fin"];env=np.clip((t-x0+.3)/.6,0,1)*np.clip((x1+.6-t)/1.2,0,1)
    if "tormenta" in D:y+=env*(.20*banda(900,7500)+.42*banda(90,420)*(.55+.45*np.sin(2*np.pi*.17*t)*np.sin(2*np.pi*.071*t+1)))
    tr=banda(20,130)
    for p in P:
        for s in p["tomas"]:
            if len(s["tm"])>6 and "rayo" in s["tm"][6]:
                q=t-(s["a"]+.8);y+=np.where(q>0,.95*tr*np.clip(q/.05,0,1)*np.exp(-np.maximum(q,0)*1.15),0)
            if len(s["tm"])>6 and "sirena" in s["tm"][6]:
                q=np.clip(t-s["a"],0,None);fr0=880+330*np.sin(2*np.pi*.42*q-1.2);ph=2*np.pi*np.cumsum(fr0)/sr;w=np.clip((t-s["a"]+.25)/.7,0,1)*np.clip((s["b"]+1.3-t)/1.5,0,1);x=w*(np.sin(ph)+.25*np.sin(2*ph));z=x.copy()
                for dl,g in ((.11,.5),(.23,.38),(.41,.27),(.67,.17)):
                    m=int(dl*sr);z[m:]+=g*x[:-m]
                y+=.085*z
            if s["tm"][1]=="mar":
                w=np.clip((t-s["a"])/.5,0,1)*np.clip((s["b"]+.3-t)/.6,0,1);y+=w*.30*banda(150,1800)*(.45+.55*np.sin(2*np.pi*.19*(t-s["a"])-1)**2)
    for i0,i1,tipo in D.get("mar",[]):
        x0,x1=P[i0]["a"],P[i1]["fin"];e=np.clip((t-x0+.3)/.9,0,1)*np.clip((x1+.7-t)/1.3,0,1)
        if tipo=="ola":y+=e*(.5*banda(28,150)*(.7+.3*np.sin(2*np.pi*.13*t))+.27*banda(180,2600)*(.6+.4*np.sin(2*np.pi*.21*t)))
        else:y+=e*.2*banda(160,1500)*(.35+.65*np.sin(2*np.pi*.12*(t-x0))**2)
    (np.clip(y*.7,-1,1)*32767).astype("<i2").tofile("amb.raw")
def componer():
    """Arma musica.wav desde una pista: "tramos" lista [inicio, fin] en segundos de la pista, o un numero = silencio. Sirve para calzar los golpes con los cortes."""
    C=D["musica"];x=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",C["pista"],"-ar","48000","-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2);f=960;y=np.zeros((f,2),np.float32)
    for s in C["tramos"]:
        if not isinstance(s,list):y=np.vstack([y,np.zeros((int(s*48000),2),np.float32)]);continue
        i,j=int(s[0]*48000),int(s[1]*48000);z=x[max(0,i-f):j].copy()
        if i<f:z=np.vstack([np.zeros((f-i,2),np.float32),z])
        if i>=f:z[:f]*=np.sqrt(np.linspace(0,1,f))[:,None]
        y[-f:]*=np.sqrt(np.linspace(1,0,f))[:,None];y[-f:]+=z[:f];y=np.vstack([y,z[f:]])
    subprocess.run(["ffmpeg","-y","-v","error","-f","f32le","-ar","48000","-ac","2","-i","-","musica.wav"],input=y[f:].astype(np.float32).tobytes(),check=True)
def audio():
    """La musica baja con una curva fija cuando hay voz; la voz solo recibe un volumen fijo.
    short.json "musica": pausa = dB de la musica respecto de la voz en las pausas; voz = dB extra que baja mientras hablan."""
    q=json.load(open("plan.json"));T=q["T"];P=q["P"];ambiente(T,P);"tramos" in D.get("musica",{}) and componer();raw=["-f","s16le","-ar","48000","-ac","1"];C={"pausa":-6,"voz":-6,**D.get("musica",{})}
    vz=nivel(*raw,"-i","voz.raw")[0]+3;mu=nivel("-i","musica.wav")[0]
    r=subprocess.run(["ffmpeg","-v","error","-i","musica.wav","-af","equalizer=f=2200:t=q:w=0.8:g=-3","-ar","48000","-ac","2","-f","f32le","-"],capture_output=True);x=np.frombuffer(r.stdout,np.float32).reshape(-1,2);n=int(T*48000);x=x[:n] if len(x)>=n else np.vstack([x,np.zeros((n-len(x),2),np.float32)])
    t=np.arange(n)/48000;e=np.zeros(n)
    for p in P:e=np.maximum(e,np.clip((t-p["v0"]+.12)/.12,0,1)*np.clip((p["v0"]+p["d"]+.38-t)/.38,0,1))
    (x*10**((vz+C["pausa"]-mu+C["voz"]*e)/20)[:,None]).astype(np.float32).tofile("mus.raw")
    subprocess.run(["ffmpeg","-y","-v","error",*raw,"-i","voz.raw","-f","f32le","-ar","48000","-ac","2","-i","mus.raw",*raw,"-i","amb.raw","-filter_complex",f"[0]asplit[v][k];[2]pan=stereo|c0=c0|c1=c0,volume={C.get('ambiente',.5)}[a0];[a0][k]sidechaincompress=threshold=0.015:ratio=5:attack=30:release=450[ad];[v]pan=stereo|c0=c0|c1=c0[vs];[vs][1][ad]amix=inputs=3:normalize=0:duration=first,afade=t=out:st={T-1.2}:d=1.2","-ar","48000","-c:a","pcm_f32le","crudo.wav"],check=True)
    i,tp=nivel("-i","crudo.wav");g=-1-tp;print("voz",round(vz,1),"musica en pausas",round(vz+C["pausa"],1),"con voz",round(vz+C["pausa"]+C["voz"],1),"| mezcla",round(i+g,1),"LUFS, ganancia fija",round(g,1),"dB");subprocess.run(["ffmpeg","-y","-v","error","-i","crudo.wav","-af",f"volume={g}dB","-c:a","pcm_s16le","mezcla.wav"],check=True)
if __name__=="__main__":
    c=sys.argv[1]
    if c=="plan":
        T,P=plan();print("TOTAL",round(T,2));[print(p["i"],p["s"],round(p["a"],2),round(p["fin"],2),[(s["tm"][1],round(s["b"]-s["a"],1)) for s in p["tomas"]]) for p in P]
    elif c=="audio":audio()
    elif c=="foto":
        P=json.load(open("plan.json"))["P"];os.makedirs("fotos",exist_ok=True)
        for s in sys.argv[2:]:
            t=float(s);p=next(q for q in P if q["a"]<=t<q["fin"]);cuadro(p,t,int(t*30)).save(f"fotos/{s}.jpg",quality=88)
    elif c=="render":
        q=json.load(open("plan.json"));N=int(q["T"]*FPS);os.makedirs("seg",exist_ok=True);K=16;c=[N*i//K for i in range(K+1)]
        with Pool(4) as po:
            for k in po.imap_unordered(tramo,[(i,c[i],c[i+1],q["P"]) for i in range(K)]):print("tramo",k,flush=True)
        open("seg/l.txt","w").write("".join(f"file '{i:02d}.mp4'\n" for i in range(K)));print("FIN")
