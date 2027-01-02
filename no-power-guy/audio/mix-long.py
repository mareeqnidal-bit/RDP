# makes every sound from noise and tones, places each on the second it is seen, and mixes it under the voice
import json,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;D=90.0;N=int(D*SR);L=np.zeros((N+SR*4,2));rs=np.random.RandomState(4)
v,sr=sf.read('audio/voice-long.wav');v=resample_poly(v,2,1)
def T(d):return np.arange(int(d*SR))/SR
def nz(d):return rs.randn(int(d*SR))
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a):return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def hp(x,a):return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def env(t,a,d):return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
def put(t,x,g=.25,pan=0):
    x=x/(np.abs(x).max()+1e-9)*g;i=int(t*SR);L[i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.41;L[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.41
def whoosh(d,lo,hi,pk=.4):
    t=T(d);e=np.exp(-((t/d-pk)/.22)**2);return bp(nz(d),lo,hi)*e
def bell(f,d,m=(1,2.76,5.4)):
    t=T(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+2*i)/d*1.6)/(i+1.3) for i,k in enumerate(m))*np.minimum(1,t/.004)
def fire(d):
    t=T(d);c=np.zeros_like(t);[c.__setitem__(slice(i,i+200),c[i:i+200]+rs.randn(200)*np.exp(-np.arange(200)/40)*rs.rand()) for i in rs.randint(0,len(t)-200,int(d*45))]
    return bp(nz(d),120,900)*env(t,.05,d*.5)+hp(c,1500)*.8*env(t,.03,d*.7)
def boom(d,f0=90,f1=28):
    t=T(d);f=f1+(f0-f1)*np.exp(-t*6);return np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.005,d*.28)+lp(nz(d),220)*env(t,.004,d*.18)*.7
def step(t,g=.05,p=0):put(t,bp(nz(.09),180,1400)*env(T(.09),.003,.02),g,p)
def crowd(d,f=1.0,syl=6.5):# many small voices: buzzy tones through moving mouth shapes
    t=T(d);o=np.zeros_like(t)
    for k in range(9):
        f0=(230+rs.rand()*190)*f*(1+.06*np.sin(2*np.pi*(rs.rand()*2+1)*t+k));ph=np.cumsum(f0)/SR;w=((ph%1)*2-1);a=np.clip(np.sin(2*np.pi*(syl+rs.rand()*1.5)*t/2+rs.rand()*6)**2,0,1)**1.5
        o+=bp(w,650+rs.rand()*250,1300)*a+bp(w,2200,3000)*a*.3+bp(nz(d),1500,3500)*a*.02
    return o*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.25)
J=json.load(open('audio/timeline-long.json'))['shots'];put0=put
at={x['new']:x for x in J if 'new' in x};old=[x for x in J if 'frm' in x]
def m2(t):# an old time to its place in the long film
    best=None
    for x in old:
        for (n0,o0),(n1,o1) in zip(x['map'],x['map'][1:]):
            if o0-.30<=t<o1 and (best is None or o0<=t):best=n0+(t-o0)*((n1-n0)/(o1-o0) if t>=o0 else 1)
    return best if best is not None else t+1e3
def put(t,x,g=.25,pan=0):
    n=m2(t)
    if n<D:put0(n,x,g,pan)
def step(t,g=.05,p=0):put(t,bp(nz(.09),180,1400)*env(T(.09),.003,.02),g,p)
def step0(t,g=.05,p=0):put0(t,bp(nz(.09),180,1400)*env(T(.09),.003,.02),g,p)
# the place: light wind that turns into a roar and back
t=T(D);w=bp(nz(D),180,700);w/=np.abs(w).max();w*=.05*(1+.5*np.sin(t*.7)+.3*np.sin(t*1.9))
dk=m2(14.6);sz=m2(15.9);hu=m2(22.9);q0=m2(23.2);st=m2(25.0);bo=m2(26.6)
m=np.interp(t,[0,dk,dk+1,sz,sz+2,at['cried']['s'],at['warm']['s'],at['warm']['s']+.5,at['walk']['e'],hu,q0,st-.1,st+.1,bo-.05,bo+.1,D],[0,0,.35,.6,.7,.55,.55,.28,.5,.85,.10,.18,.6,1,0,0])
w*=np.interp(t,[0,q0-.1,q0+.1,st-.1,st,D],[1,1,.2,.2,1,1]);r=lp(nz(D),110);r/=np.abs(r).max();r2=bp(nz(D),90,420);r2/=np.abs(r2).max()
L[:N,0]+=w+(r*.30+r2*.10)*m;L[:N,1]+=np.roll(w,4000)+(r*.30+np.roll(r2,3000)*.10)*m
# powers
put(1.35,whoosh(.8,300,1200,.8),.05);put(2.12,fire(1.0),.24);put(2.14,whoosh(.5,200,1800),.2);put(2.24,crowd(.9,1.1,4),.06)
for i in range(6):
    if i>=3:i+=1
    put(2.68+i*.07,bell(520*2**([0,2,4,5,7,9,11][i]/12),.7),.05,(i-3)/4)
put(3.50,fire(.8),.25);put(3.50,whoosh(.45,200,1600),.17)
put(4.18,boom(.4,160,60),.16);put(4.2,hp(nz(.5),3000)*env(T(.5),.01,.12)+bell(2300,.5)*.3+bell(3100,.5)*.25,.16)
for k in range(7):put(4.86+k*.09,hp(nz(.09),900)*np.sign(np.sin(2*np.pi*95*T(.09)))*env(T(.09),.002,.03),.11+.05*rs.rand(),rs.rand()-.5)
put(4.85,boom(.5,200,50),.17)
put(5.54,whoosh(.75,350,2600,.35),.22,.2);put(6.22,boom(.5,120,45),.22);put(6.26,bp(nz(.35),300,900)*env(T(.35),.01,.09),.09)
gt=T(.8);put(7.0,bp(nz(.8),250,900)*np.abs(np.sin(gt*38))*np.exp(-((gt-.35)/.28)**2),.12);[put(7.2+i*.11,bell(900+i*170,.3),.04) for i in range(5)]
# cake, blow, nothing
put(8.6,whoosh(.35,900,4000,.35),.10);put(8.82,crowd(.5,1.2,8),.05)
put(9.2,whoosh(.3,300,1500),.09);put(9.7,bp(nz(.22),500,2500)*env(T(.22),.006,.05),.16);tt=T(.42);put(9.78,np.sin(2*np.pi*np.cumsum(420-430*tt)/SR)*env(tt,.02,.16),.06)
put(10.76,crowd(1.95,1.15,9.5),.12);put(10.9,crowd(1.7,1.35,11),.06,.4)
put(12.95,bell(330,1.2),.045);put(13.35,bell(277,1.4),.045)
# sky goes dark, meteor
put(14.6,boom(2.2,60,24),.42);put(14.6,whoosh(1.1,80,600,.5),.22);put(15.7,boom(2.6,50,22),.45);put(15.0,crowd(.7,1.2,3),.05)
put(17.86,fire(.85),.3);put(17.86,whoosh(.6,150,1500,.3),.22);put(18.45,hp(nz(.6),2500)*env(T(.6),.05,.2),.07)
put(19.05,boom(.6,140,50),.25);put(19.08,hp(nz(.5),2500)*env(T(.5),.1,.2),.12)
for k in range(22):put(19.66+abs(rs.randn())*.16,bell(1700+rs.rand()*3200,.35),.055,rs.rand()*1.4-.7)
put(19.66,hp(nz(.4),1800)*env(T(.4),.002,.09),.2);put(20.1,crowd(1.4,1.25,5),.075)
for k in range(5):step(20.15+k*.21,.05,-.5+k*.25)
step(21.75,.09);step(22.15,.09);put(22.35,whoosh(.4,250,1400,.6),.13)
# quiet: a heart, then a glow
for a in(23.3,24.05,24.62):put(a,boom(.22,75,45),.26);put(a+.17,boom(.2,65,40),.17)
tt=T(1.25);ch=sum(np.sin(2*np.pi*f*tt+i)*(.6+.4*np.sin(tt*9+i)) for i,f in enumerate((262,392,523,659,784)));put(23.72,ch*(tt/1.25)**2,.13)
# it stops
put(25.03,boom(2.0,170,30),.6);put(25.03,whoosh(.7,300,5000,.12),.3);tt=T(1.6);ch=sum(np.sin(2*np.pi*f*tt+i)*(.7+.3*np.sin(tt*13+i))for i,f in enumerate((131,262,392,523,659)));put(25.05,ch*np.minimum(1,tt/.05)*np.minimum(1,(1.6-tt)/.1),.15)
for k in range(12):put(25.9+k*.055+rs.rand()*.02,bp(nz(.08),400,3000)*env(T(.08),.002,.02),.06+k*.008,rs.rand()-.5)
put(26.6,boom(2.6,120,24),.75);put(26.6,bp(nz(2.2),100,3000)*env(T(2.2),.004,.45),.32)
for k in range(26):put(26.9+k*.09+rs.rand()*.06,bell([784,988,1175,1319,1568,1976][rs.randint(6)],.9),.028*(1-k/34),rs.rand()*1.6-.8)
# seven
put(30.02,whoosh(.35,300,3000,.8),.10)
for i,f in enumerate((523,659,784,988,1047)):put(30.2+i*.035,bell(f,1.6),.075,(i-2)/4)
put(30.2,boom(.9,110,45),.27)
put(31.2,whoosh(1.0,200,1500,.4),.12);put(31.35,crowd(1.9,1.2,4.5),.11);put(31.5,crowd(1.6,1.45,6),.05,-.4);put(32.0,fire(.8),.06,-.6)
# cake again
put(34.58,bp(nz(.12),600,4000)*env(T(.12),.003,.03),.2)
for a in(34.8,35.02,35.24):put(a,bp(nz(.07),300,1500)*env(T(.07),.008,.02),.08)
put(35.3,crowd(.6,1.25,9),.06)
for i,f in enumerate((784,988,1175)):put(35.3+i*.07,bell(f,.6),.05)
# ---- the new shots
def pop(t,g=.1,f=1):put0(t,bp(nz(.12),300*f,1800*f)*env(T(.12),.004,.03),g)
def slide(t,d,f0,f1,g):x=T(d);put0(t,np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*x/d)/SR)*np.minimum(1,x/.03)*np.minimum(1,(d-x)/.06),g)
def shine(t,d,g):x=T(d);put0(t,sum(np.sin(2*np.pi*f*x+i)*(.6+.4*np.sin(x*9+i)) for i,f in enumerate((262,392,523,659,784)))*np.minimum(1,x/(d*.6))*np.minimum(1,(d-x)/.25),g)
def hic(t,g):# a hiccup: a voice that jumps up and is cut off
    x=T(.13);f=330+900*(x/.13)**2;ph=np.cumsum(f)/SR;w=(ph%1)*2-1;put0(t,(bp(w,500,1100)+bp(w,1800,2900)*.5)*np.minimum(1,x/.01)*np.minimum(1,(.13-x)/.012),g)
q=at['touch'];k=q['k'];pop(k['touch'],.14,.7);put0(k['lit'],bell(784,1.4),.08);put0(k['lit']+.06,bell(1175,1.2),.06);put0(k['lit'],whoosh(.6,400,2600,.3),.12);put0(k['lit']+.3,crowd(.8,1.2,5),.06)
q=at['every stone'];d=(q['e']-q['s'])/6
for i in range(6):pop(q['s']+i*d+.08,.16,.65);put0(q['s']+i*d+.02,whoosh(.16,400,2200),.05)
q=at['try'];put0(q['s']+.12,whoosh(.3,300,1500),.10);pop(q['s']+.42,.10,.8)
q=at['chili'];k=q['k']
for i in range(8):
    t0=q['s']+.18+i*.238
    if t0<k['hot']-.15:put0(t0,bp(nz(.07),900,5000)*env(T(.07),.002,.018),.11);put0(t0+.05,bp(nz(.05),1200,6000)*env(T(.05),.002,.012),.07)
slide(k['hot']-.35,.85,500,1500,.035);put0(k['hot']-.2,hp(nz(1.5),2500)*np.minimum(1,T(1.5)/.35)*np.minimum(1,(1.5-T(1.5))/.4),.07)
for i,a in enumerate((0,.38,.72)):hic(k['hic']+a,.17 if i else .12)
put0(k['hic']+.55,crowd(1.2,1.25,10),.08)
q=at['jump'];k=q['k'];put0(k['leap']-.02,whoosh(.5,300,2400,.3),.18);pop(k['leap'],.10,.7);slide(k['leap']+.75,k['fall']-k['leap']-.75,1250,420,.035)
for i in range(9):put0(k['leap']+.12+i*.2,bp(nz(.09),250,1200)*env(T(.09),.02,.03),.06)
q=at['buried'];put0(q['s']+.02,boom(.6,110,38),.36);put0(q['s']+.02,bp(nz(.8),400,4500)*env(T(.8),.004,.2),.24);put0(q['s']+.62,crowd(1.2,1.25,10.5),.10)
q=at['cart'];k=q['k'];x=T(1.3);put0(q['s']+.45,bp(((np.cumsum(70+12*np.sin(x*9)+x*18)/SR%1)*2-1),350,1500)*np.minimum(1,x/.2)*np.minimum(1,(1.3-x)/.2),.05)
d=k['hit']-k['roll'];put0(k['roll'],bp(nz(d+.1),80,420)*np.linspace(.3,1,int((d+.1)*SR)),.26);put0(k['hit']+.09,boom(.5,150,48),.42);put0(k['hit']+.09,bell(420,.5)+bp(nz(.5),700,3000)*env(T(.5),.002,.04)*2,.15)
for i in range(3):step0(k['hit']+.45+i*.37,.10)
put0(k['hit']+.25,crowd(1.0,1.2,10),.09)
q=at['louder'];put0(q['s'],crowd(q['e']-q['s']+.1,1.15,9.5),.15);put0(q['s']+.2,crowd(q['e']-q['s']-.2,1.38,11),.08,.5);put0(q['s']+.1,crowd(q['e']-q['s'],1.0,8.5),.08,-.5)
q=at['sit'];pop(q['s']+.05,.08,.5);put0(q['s']+.3,bell(330,1.8),.04);put0(q['s']+1.5,bell(277,1.8),.04);put0(q['s']+.1,crowd(1.0,1.2,9),.02,-.7)
q=at['blank'];put0(q['s']+.2,bell(247,1.8),.04)
q=at['asked'];put0(q['s']+.25,bp(nz(.4),900,3500)*np.exp(-((T(.4)-.2)/.09)**2),.05);shine(q['s']+1.7,1.1,.07)
q=at['coming'];put0(q['s'],crowd(1.2,1.25,4),.05);put0(q['s'],whoosh(1.4,60,500,.7),.2)
q=at['bounce'];k=q['k']
for i in range(14):put0(q['s']+.08+i*.085,hp(nz(.09),900)*np.sign(np.sin(2*np.pi*95*T(.09)))*env(T(.09),.002,.03),.10+.05*rs.rand(),rs.rand()-.5)
put0(k['hit'],boom(.9,220,45),.4);put0(k['hit'],bell(1500,.6)+bell(2230,.6),.10);put0(k['hit']+.06,hp(nz(.5),1500)*env(T(.5),.002,.08),.2)
q=at['cried'];put0(q['s']+.85,boom(.5,110,40),.34)
def wah(t,d,f,g):x=T(d);ph=np.cumsum(f*(1+.18*np.sin(np.pi*x/d))*(1+.02*np.sin(x*44)))/SR;w=(ph%1)*2-1;put0(t,(bp(w,700,1250)+bp(w,2300,3100)*.35)*np.minimum(1,x/.05)*np.minimum(1,(d-x)/.12),g)
for i in range(4):wah(q['s']+1.2+i*.42,.36,390-i*12,.075)
q=at['ran'];put0(q['s'],crowd(1.5,1.35,4.5),.09)
for i in range(18):step0(q['s']+.04+i*.077,.09,rs.rand()*1.6-.8)
q=at['warm'];shine(q['s']+.6,q['e']-q['s']-.6,.10)
for a in(.35,1.2):put0(q['s']+a,boom(.22,75,45),.24);put0(q['s']+a+.17,boom(.2,65,40),.16)
q=at['walk'];[step0(q['s']+.1+i*.46,.14) for i in range(4)];shine(q['s'],q['e']-q['s'],.05)
q=at['behind'];k=q['k'];put0(k['lit']-.25,whoosh(.35,300,3000,.8),.10);put0(k['lit'],boom(1.0,110,42),.28)
for i,f in enumerate((523,659,784,1047)):put0(k['lit']+i*.05,bell(f,1.8),.075,(i-1.5)/3)
put0(k['lit']+.5,crowd(.9,1.2,3.5),.05)
q=at['lifted'];put0(q['s'],crowd(q['e']-q['s']+.1,1.2,5),.12);put0(q['s']+.1,crowd(q['e']-q['s'],1.45,6.5),.07,.4);put0(q['s'],whoosh(.4,300,1800),.12)
q=at['still on it'];put0(q['s'],whoosh(.25,300,1500),.07);put0(q['s']+.8,bell(660,.5),.04)
L=L[:N]
# the voice always wins
V=np.zeros(N);n=min(N,len(v));V[:n]=v[:n];V=hp(V,75);V=np.tanh(V*1.7)/1.25;V/=np.abs(V).max();e=lp(np.abs(V),6);e=np.clip(e/(.22*e.max()),0,1);L*=(1-.42*e)[:,None]
X=L*.95+V[:,None]*.78;f=np.ones(N);k=int(.18*SR);f[-k:]=np.linspace(1,0,k);X=np.tanh(X*f[:,None]*1.05)
sf.write('audio/mix-long.wav',X/np.abs(X).max()*.88,SR,subtype='PCM_16')
