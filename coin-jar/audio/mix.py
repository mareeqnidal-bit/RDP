# makes every sound from noise and tones, places each on the second it is seen, and mixes it quietly under the voice
# run in coin-jar/, writes audio/mix.wav
import numpy as np,soundfile as sf,subprocess,io
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;D=60.0;MUSIC=.055;N=int(D*SR);L=np.zeros((N+SR*5,2));rs=np.random.RandomState(4)
v,sr=sf.read('audio/voice.wav');v=v if v.ndim==1 else v.mean(1);g=np.gcd(SR,sr);v=resample_poly(v,SR//g,sr//g)
def T(d):return np.arange(int(d*SR))/SR
def nz(d):return rs.randn(int(d*SR))
r2=np.random.RandomState(9)
def bed():return np.concatenate([nz(30.0),r2.randn(N-int(30*SR))])# noise as long as the film
def bp(x,a,b):return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
def lp(x,a):return sosfilt(butter(2,a,'low',fs=SR,output='sos'),x)
def hp(x,a):return sosfilt(butter(2,a,'high',fs=SR,output='sos'),x)
def env(t,a,d):return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
def hold(t,a,b):return np.clip(np.minimum(t/a,(t[-1]-t)/b),0,1)
def put(t,x,g=.25,pan=0):
    x=x/(np.abs(x).max()+1e-9)*g;i=int(t*SR);L[i:i+len(x),0]+=x*np.sqrt((1-pan)/2)*1.41;L[i:i+len(x),1]+=x*np.sqrt((1+pan)/2)*1.41
def whoosh(d,lo,hi,pk=.4):t=T(d);return bp(nz(d),lo,hi)*np.exp(-((t/d-pk)/.22)**2)
KEY=(2,5,7,9,10)# the music is in D minor, so every chime lands on one of its notes
def tune(f):
    n=12*np.log2(f/440)+69;c=[k for k in range(int(n)-3,int(n)+5) if k%12 in KEY];return 440*2**((min(c,key=lambda k:abs(k-n))-69)/12)
def chime(f,d):return bell(tune(f),d)
def bell(f,d,m=(1,2.76,5.4)):
    t=T(d);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+2*i)/d*1.6)/(i+1.3) for i,k in enumerate(m))*np.minimum(1,t/.004)
def iron(f,d):return bell(f,d,(1,1.51,2.32,3.17,4.4))
def boom(d,f0=90,f1=28):
    t=T(d);f=f1+(f0-f1)*np.exp(-t*6);return np.sin(2*np.pi*np.cumsum(f)/SR)*env(t,.005,d*.28)+lp(nz(d),220)*env(t,.004,d*.18)*.7
def step(t,g=.06,p=0,f=1):put(t,bp(nz(.09),180*f,1400*f)*env(T(.09),.003,.02),g,p);put(t,bell(150*f,.12),g*.6,p)# feet on boards ring a little
def pop(t,g=.1,f=1,p=0):put(t,bp(nz(.12),300*f,1800*f)*env(T(.12),.004,.03),g,p)
def slide(t,d,f0,f1,g):x=T(d);put(t,np.sin(2*np.pi*np.cumsum(f0+(f1-f0)*x/d)/SR)*hold(x,.03,.06),g)
def chord(d,fs):x=T(d);return sum(np.sin(2*np.pi*f*x+i)*(.6+.4*np.sin(x*9+i)) for i,f in enumerate(fs))
def tick(t,g=.06,f=2100,p=0):put(t,hp(nz(.03),1800)*env(T(.03),.001,.005)+bell(f,.03)*.5,g,p)
def splash(t,d,g,p=0):put(t,bp(nz(d),300,5200)*env(T(d),.015,d*.25)+lp(nz(d),400)*env(T(d),.01,d*.2),g,p)
def wood(t,g,p=0):put(t,bp(nz(.35),350,3200)*env(T(.35),.002,.05)+bell(190,.35)*.6,g,p)
def creak(t,d,f,g,p=0):x=T(d);ph=np.cumsum(f*(1+.25*np.sin(x*7)+.12*np.sin(x*23)))/SR;put(t,bp((ph%1)*2-1,350,1700)*hold(x,.08,.12),g,p)
def crowd(d,f=1.0,syl=6.5):# many small voices: buzzy tones through moving mouth shapes
    t=T(d);o=np.zeros_like(t)
    for k in range(9):
        f0=(230+rs.rand()*190)*f*(1+.06*np.sin(2*np.pi*(rs.rand()*2+1)*t+k));ph=np.cumsum(f0)/SR;w=((ph%1)*2-1);a=np.clip(np.sin(2*np.pi*(syl+rs.rand()*1.5)*t/2+rs.rand()*6)**2,0,1)**1.5
        o+=bp(w,650+rs.rand()*250,1300)*a+bp(w,2200,3000)*a*.3+bp(nz(d),1500,3500)*a*.02
    return o*np.minimum(1,t/.08)*np.minimum(1,(d-t)/.25)
def growl(d,f,wob=5):# the giant's own voice: very low buzz through a big mouth
    x=T(d);ph=np.cumsum(f*(1+.12*np.sin(2*np.pi*wob*x)))/SR;w=(ph%1)*2-1;return (bp(w,70,420)+bp(w,500,900)*.35+bp(nz(d),80,500)*.25)*hold(x,.06,.2)
def heart(t,g):put(t,boom(.22,75,45),g);put(t+.17,boom(.2,65,40),g*.65)
def coin(t,g=.06,f=1,p=0):# a coin on glass: two high notes close together
    for i,(q,k) in enumerate(((1568,1),(2093,.8))):put(t+i*.05,iron(tune(q*f),.6)+chime(q*f,.6)*.6,g*k,p)
def swirl(t0,d,g):x=T(d);put(t0,bp(nz(d),200,2600)*(.55+.45*np.sin(2*np.pi*(2+3*x/d)*x))*(x/d)**1.2*np.minimum(1,(d-x)/.05),g)
# ---- the place: small waves by day, a low hum at night
t=T(D);w=bp(bed(),200,900);w/=np.abs(w).max();lap=np.clip(np.sin(t*1.15)+.5*np.sin(t*1.9+1),0,2)**1.5
w*=.040*(.45+.4*lap)*np.interp(t,[0,18.4,19,20.4,30,30.3,32.4,33,43.5,47.5,60],[1,1,.4,1.3,1.3,.15,.15,.6,.6,1,1])
r=lp(bed(),110);r/=np.abs(r).max();m=np.interp(t,[0,9,10.8,12.8,13.2,18.6,19.6,29.8,30.1,32.6,33.8,43.4,46,47.4],[0,0,.7,.9,.3,.3,1,1,.10,.10,.6,.6,.3,0],right=0)
L[:N,0]+=w+r*.20*m;L[:N,1]+=np.roll(w,5000)+r*.20*m
# ---- the jar and the two buttons
put(0,whoosh(.5,300,1600,.2),.05);coin(1.15,.05,1,-.2);coin(1.6,.05,1.2,.2)
def press(t,k):put(t-.36,whoosh(.3,400,2400,.7),.05);tick(t,.10,900);pop(t+.02,.09,.8);[put(t+.05+i*.05,chime(f,.8),.045,(i-.5)*.6) for i,f in enumerate(k)]
press(2.98,(587,880))
for i in range(10):tick(3.45+i*.09,.05,1500+i*90,(i%2)*.4-.2)
put(4.3,whoosh(.45,300,1800,.8),.05);coin(4.78,.08)
press(5.88,(784,1175));put(6.12,chime(1319,.8),.05);put(6.7,whoosh(.35,300,1800,.8),.05);coin(7.08,.08,1.1)
put(8.0,chime(440,.9),.05);tick(8.0,.05,1200);tick(8.25,.05,1200)
# ---- he wakes up
x=T(.75);put(9.5,bp(nz(.75),1200,5200)*hold(x,.1,.3),.05);[tick(9.55+i*.07,.03,2600+rs.rand()*900,rs.rand()-.5) for i in range(10)]
put(9.2,growl(1.2,38,1.5),.08);put(10.65,boom(1.4,60,24),.32);put(10.7,growl(.55,48,4),.12);splash(10.7,.9,.10)
put(11.5,boom(1.4,95,26),.42);splash(11.55,1.2,.14);put(11.55,chord(1.35,(147,175,220))*hold(T(1.35),.05,.5),.08);put(12.24,growl(.7,54,6),.18);put(12.28,boom(.8,90,30),.30)
# ---- nobody
put(13.02,chime(440,1.6),.04);put(14.25,chime(349,1.8),.04);[put(14.9+i*.35,chime(1900+i*110,.12),.010,.5) for i in range(2)];[tick(15.2+i*.06,.03,1800,-.5) for i in range(4)];put(15.6,chime(294,1.6),.04)
put(16.1,chord(1.6,(220,294,349))*hold(T(1.6),.4,.6),.04);tick(16.85,.04,1700);tick(17.0,.04,1500)
x=T(1.0);put(17.15,hp(nz(1.0),2500)*env(x,.05,.35),.07);[put(17.2+i*.08,chime(1568-i*110,.5),.022,(i%2)-.5) for i in range(8)]
put(18.9,whoosh(.9,80,700,.8),.12);put(19.42,boom(1.9,80,24),.55);put(19.42,bp(nz(1.4),120,2500)*env(T(1.4),.004,.22),.18);put(19.72,boom(1.2,60,24),.22)
# ---- over the wall, and the tower
put(20.52,boom(1.0,80,26),.38);creak(21.0,.7,40,.05);put(21.0,whoosh(.95,60,600,.7),.14);put(21.93,boom(1.5,110,24),.58);put(21.93,bp(nz(.9),150,2600)*env(T(.9),.003,.14),.22);splash(21.98,1.2,.16)
for i in range(7):put(22.05+i*.06,bp(nz(.1),250,1700)*env(T(.1),.002,.03),.07*(1-i/9),rs.rand()-.5)
creak(22.3,.6,48,.09);put(22.3,whoosh(.8,80,900,.7),.10);put(23.16,boom(.8,130,34),.42);put(23.16,bp(nz(.35),400,4200)*env(T(.35),.002,.06),.26);put(23.17,iron(392,1.1),.10)
for i in range(3):put(23.42+i*.2,bp(nz(.14),250,2600)*env(T(.14),.003,.035),.15);put(23.42+i*.2,boom(.25,90,40),.16)
# ---- lunch money
put(24.4,whoosh(.25,400,2400),.07);[put(24.46+i*.12,chime(1568+i*180,.4),.03,-.3+i*.2) for i in range(3)]
coin(25.79,.09);put(25.82,whoosh(.5,500,2400,.5),.04);put(26.42,iron(tune(988),.5),.10);wood(26.42,.10);x=T(.4);put(26.5,np.sin(2*np.pi*np.cumsum(520-300*x/.4)/SR)*hold(x,.02,.1),.05);[tick(26.88+i*.1,.03,2600) for i in range(2)]
# ---- the town goes up
put(27.45,boom(1.8,70,22),.50);creak(27.5,1.3,42,.13);creak(28.2,1.4,60,.08);put(27.5,whoosh(1.7,60,700,.6),.16);splash(27.6,1.6,.16);put(28.0,crowd(1.7,1.4,4.5),.06);put(28.75,growl(1.15,44,5),.22);put(28.9,whoosh(1.0,80,900,.8),.12)
for i in range(5):wood(28.0+i*.33,.05,rs.rand()-.5)
# ---- quiet, a heart, and one small sound
for a in(30.12,30.75,31.35):put(a,boom(.22,75,45),.20);put(a+.17,boom(.2,65,40),.13)
coin(31.93,.20);[coin(31.93+a,.20*k) for a,k in((.36,.45),(.6,.22))];put(31.95,chime(880,1.6),.06)
press(33.25,(587,880));put(33.27,chord(.7,(294,440,587))*hold(T(.7),.03,.4),.06);put(33.3,chime(1175,1.2),.06)
put(34.18,whoosh(.35,400,3400,.3),.10);coin(34.2,.07);x=T(.85);put(34.25,bp(nz(.85),900,3600)*(.5+.5*np.sin(2*np.pi*13*x))*hold(x,.15,.1),.06)
put(35.45,whoosh(.48,300,3200,.85),.14);put(35.92,boom(.9,170,40),.45);put(35.92,iron(tune(784),1.2),.22);put(35.92,hp(nz(.1),900)*env(T(.1),.001,.02),.22);put(36.0,growl(.45,84,9),.13);[tick(36.3+i*.12,.05,1100) for i in range(3)]
coin(36.86,.13);coin(37.31,.14,1.19)
press(38.25,(698,1047));put(38.28,chord(.8,(349,440,587))*hold(T(.8),.03,.4),.07);put(38.35,crowd(.65,1.25,5),.06);[coin(38.6+i*.09,.045,1+.1*i,(i-2)*.3) for i in range(5)]
# ---- ice, fire, a house
put(39.2,whoosh(.42,600,4500,.85),.12);put(39.62,boom(.7,140,40),.34);[put(39.62+i*.045,iron(1760+rs.rand()*1500,.5),.06,rs.rand()*1.2-.6) for i in range(9)];put(39.66,hp(nz(.5),2800)*env(T(.5),.01,.14),.09)
put(40.42,whoosh(.4,300,2600,.85),.13);put(40.82,boom(.8,130,36),.38);x=T(.68);put(40.82,(lp(nz(.68),900)+hp(nz(.68),2500)*.25)*hold(x,.03,.15),.17);put(40.95,growl(.5,88,10),.13);[tick(41.0+i*.07,.03,1800+rs.rand()*1500,rs.rand()-.5) for i in range(6)]
slide(41.6,1.1,1175,294,.05);put(41.7,whoosh(1.0,80,900,.92),.18);put(42.72,boom(1.9,150,22),.72);put(42.72,iron(147,1.7),.20);put(42.72,bp(nz(.8),150,3500)*env(T(.8),.002,.13),.26);splash(42.8,1.0,.18);put(43.05,iron(220,.6),.05)
# ---- pulled inside
for i in range(18):coin(43.75+i*.075,.030+.001*i,.8+.03*i,rs.rand()-.5)
put(43.7,chord(1.2,(294,349,440,587))*(T(1.2)/1.2)**1.5,.07);swirl(44.7,1.2,.17);x=T(.85);ph=np.cumsum(120+520*(x/.85)**2)/SR;put(45.03,bp((ph%1)*2-1,200,1500)*hold(x,.05,.06),.10);pop(45.9,.20,.6);put(45.9,boom(.5,140,50),.25);put(45.95,chime(587,.8),.05)
put(46.55,whoosh(.45,250,1500,.6),.08);put(47.12,whoosh(.32,300,2500,.9),.11);put(47.42,boom(.9,160,40),.48);put(47.42,iron(330,.9),.18);put(47.42,hp(nz(.08),1200)*env(T(.08),.001,.02),.18);[put(47.5+i*.05,chime(f,1.2),.05,(i-1)/2) for i,f in enumerate((587,698,880))]
# ---- small and mad
for i in range(9):tick(48.7+i*.31-(.02*i if i>4 else 0),.055,620,(i%2)*.5-.25);put(48.7+i*.31-(.02*i if i>4 else 0),iron(1047,.18),.03,(i%2)*.5-.25)
def tiny(t0,d,f):x=T(d);ph=np.cumsum(f*(1+.10*np.sin(x*50)))/SR;put(t0,bp((ph%1)*2-1,700,2400)*hold(x,.02,.08),.04)
tiny(50.78,.4,300);tiny(51.2,.13,360)
def crack(t,g):
    put(t,hp(nz(.06),1800)*env(T(.06),.001,.012),g);[put(t+.02+i*.035,iron(2300+rs.rand()*1800,.16),g*.35,rs.rand()-.5) for i in range(6)]
crack(52.38,.20);crack(52.78,.10);tiny(52.85,.24,260)
put(54.0,chime(880,1.2),.05);put(54.05,chord(1.4,(220,294,349))*(T(1.4)/1.4)**1.3*hold(T(1.4),.01,.1),.05);put(54.65,chime(1175,1.0),.05)
# ---- are you going to press it
pop(56.2,.07,1);pop(56.36,.07,1.2);put(56.25,chime(784,.8),.045);put(56.4,chime(1175,.8),.045)
for a in(57.55,58.35,59.15):crack(a,.17);put(a,boom(.45,80,34),.24)
for i in range(3):tick(57.61+i*.838,.06,900);pop(57.62+i*.838,.05,1)
tiny(58.0,.25,280);tiny(58.7,.3,320)
for a in(58.0,58.75,59.3):put(a,boom(.22,75,45),.12)
put(59.45,whoosh(.5,300,3000,.9),.10)
L=L[:N]
# ---- the music (../level-zero/audio/music.mp3, not kept in the repo). muffled at night, gone for the small sound
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../level-zero/audio/music.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype(float)[int(.94*SR):];M=m[:N].copy();assert len(M)==N
t=T(D);dark=np.interp(t,[0,9,10.5,33.2,34.2],[0,0,1,1,0]);M=M*(1-dark[:,None])+np.stack([lp(M[:,i],700) for i in(0,1)],1)*dark[:,None]*1.2
M*=np.interp(t,[0,29.4,30.0,33.1,34.0,D],[1,1,0,0,1,1])[:,None];L+=M/np.sqrt((m**2).mean())*MUSIC
# the voice: only its level is set (the second take was recorded 1.1 dB louder), nothing else is done to it
V=np.zeros(N);n=min(N,len(v));V[:n]=v[:n];V[int(27*SR):]*=10**(-1.1/20);V*=10**(-1.6/20)
e=lp(np.abs(V),6);e=np.clip(e/(.22*e.max()),0,1);L*=(1-.45*e)[:,None]*.62
f=np.ones(N);k=int(.10*SR);f[-k:]=np.linspace(1,0,k);X=(L+V[:,None])*f[:,None]
# soft ceiling for the rare peak: turn the level down for a moment, no crunch
from scipy.ndimage import minimum_filter1d,uniform_filter1d
pk=np.abs(X).max(1);g=np.minimum(1,.66/np.maximum(pk,1e-9));g=uniform_filter1d(minimum_filter1d(g,int(.012*SR)),int(.010*SR));X*=g[:,None];print('lowest gain',g.min().round(2),'peak',np.abs(X).max().round(3))
sf.write('audio/mix.wav',X,SR,subtype='PCM_16');sf.write('audio/voice_level.wav',V,SR,subtype='PCM_16');sf.write('audio/rest.wav',L,SR,subtype='PCM_16')
