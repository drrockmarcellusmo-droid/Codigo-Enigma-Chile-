import numpy as np,wave
sr=44100;T=62;t=np.arange(sr*T)/sr;rng=np.random.default_rng(7)
def lp(x,a):
    X=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/sr);return np.fft.irfft(X/(1+(f/a)**4),len(x))
o=[]
for ch in (0,1):
    d=sum(a*np.sin(2*np.pi*f*(1+0.0007*(ch*2-1))*t+p+0.6*np.sin(2*np.pi*r*t+ch)) for f,a,p,r in [(41.2,.5,0,.05),(61.74,.32,1,.07),(82.4,.22,2,.03),(98,.12,.5,.09),(123.5,.07,1.2,.11)])
    n=lp(rng.standard_normal(len(t)),380);n/=np.abs(n).max();n*=.35*(.6+.4*np.sin(2*np.pi*.06*t+ch))
    pulse=np.zeros_like(t)
    for k in np.arange(0,T,2.0):
        for off,g in ((0,1),(.28,.55)):
            u=t-k-off;m=(u>=0)&(u<.5);pulse[m]+=g*np.sin(2*np.pi*(48+30*np.exp(-u[m]*28))*u[m])*np.exp(-u[m]*11)
    o.append(d*.55+n+pulse*.5)
x=np.stack(o,1);fade=np.minimum(1,np.minimum(t/1.2,(T-t)/3))[:,None];x=x/np.abs(x).max()*.8*fade
w=wave.open("musica.wav","wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((x*32767).astype("<i2").tobytes());w.close();print("ok")
