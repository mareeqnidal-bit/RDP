# makes every sound from noise and tones, places each on the second it is seen, and mixes it quietly under the voice
# run in dragon-bowl/, writes audio/mix.wav
import numpy as np,soundfile as sf,subprocess,io
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;D=90.0;MUSIC=.055;N=int(D*SR);L=np.zeros((N+SR*5,2));rs=np.random.RandomState(4)
v,sr=sf.read('audio/voice.wav');v=v if v.ndim==1 else v.mean(1);g=int(np.gcd(SR,sr));v=resample_poly(v,SR//g,sr//g)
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

def roar(d,f=62,br=1.0):# the dragon: a torn low buzz that rises and falls, with breath
    x=T(d);u=x/d;k=np.sin(np.pi*np.clip(u*1.05,0,1))**.5;ph=np.cumsum(f*(.75+.55*k)*(1+.10*np.sin(2*np.pi*27*x)+.05*np.sin(2*np.pi*41*x)))/SR;w=(ph%1)*2-1;w2=((ph*1.505)%1)*2-1
    return (bp(w+w2*.6,70,700)+bp(w,800,1900)*.45+bp(nz(d),300,2600)*.35*br)*hold(x,.06,d*.35)
def fire(d,lo=120,hi=2400):x=T(d);return (bp(nz(d),lo,hi)+lp(nz(d),160)*1.2)*(.75+.25*np.sin(x*31+np.sin(x*13)*2))*hold(x,.06,.25)
def flap(t,g):put(t,whoosh(.42,60,620,.45),g)
def plop(t,g=.2,f=1,p=0):# one small wet drop sound
    x=T(.16);q=f*(300+620*(x/.16)**1.6);put(t,np.sin(2*np.pi*np.cumsum(q)/SR)*env(x,.004,.05),g,p);put(t,bp(nz(.06),500,2600)*env(T(.06),.002,.014),g*.35,p)
def thud(t,g=.15,f=1,p=0):put(t,boom(.4,110*f,45),g,p);put(t,bp(nz(.12),250,2200)*env(T(.12),.002,.03),g*.6,p)
def press(t,k):put(t-.36,whoosh(.3,400,2400,.7),.05);tick(t,.10,900);pop(t+.02,.09,.8);[put(t+.05+i*.05,chime(f,.8),.045,(i-.5)*.6) for i,f in enumerate(k)]
def munch(t,g=.09):[put(t+i*.05,bp(nz(.06),400,3200)*env(T(.06),.002,.014),g*(1-.2*i),(i-1)*.2) for i in range(3)]
# ---- the place: waves by day, a low hum at night, fire from 31 to 62
t=T(D);w=bp(bed(),200,900);w/=np.abs(w).max();lap=np.clip(np.sin(t*1.15)+.5*np.sin(t*1.9+1),0,2)**1.5
w*=.040*(.45+.4*lap)*np.interp(t,[0,10.4,11.6,16.4,25.4,25.8,30,31.5,61.5,62.6,90],[1,1,.5,.6,.6,.25,.25,0,0,1,1])
r=lp(bed(),110);r/=np.abs(r).max();m=np.interp(t,[0,10.4,11.6,16.3,16.6,25.5,26.9,31,43.8,48.9,49.4,50.5,52,59,62,81,82.5,90],[0,0,.9,.9,.3,.15,.8,1,1,1,.15,.10,.5,.5,0,0,.6,.5])
b=bp(bed(),90,1500);b/=np.abs(b).max();c=(rs.rand(N)>.99985)*rs.rand(N);c=np.convolve(c,hp(nz(.02),1500)*env(T(.02),.0005,.004))[:N];c/=np.abs(c).max();fk=np.interp(t,[31.3,32.8,43.8,49.2,49.5,50.5,52,59.8,62.4],[0,1,1,1,.30,.25,.7,.7,0],left=0,right=0)
b=(b*.10+c*.05)*fk*(.8+.2*np.sin(t*9+2*np.sin(t*3.7)))
L[:N,0]+=w+r*.20*m+b;L[:N,1]+=np.roll(w,5000)+r*.20*m+np.roll(b,900)
# ---- the bowl and the two buttons
for i in range(3):put(.35+i*.45,whoosh(.55,300,1700,.7),.04);plop(1.0+i*.45,.07,.8+.15*i,(i-1)*.4)
press(2.80,(587,880));[tick(3.32+i*.1,.05,1500+i*90,(i%2)*.4-.2) for i in range(7)];put(4.05,whoosh(.35,300,1800,.8),.05);thud(4.38,.13);plop(4.38,.07)
press(5.24,(784,1175));pop(5.52,.07,1.2);put(5.98,whoosh(.35,300,1800,.8),.05);thud(6.28,.13);plop(6.28,.07,1.2)
put(6.42,whoosh(.25,400,2400,.8),.06);thud(6.66,.18);[thud(a,.15,1+.12*i,(i-1)*.5) for i,a in enumerate((6.98,7.10,7.22))]
put(7.55,whoosh(1.05,200,1800,.85),.09);put(7.7,chord(.9,(294,349,440,587))*(T(.9)/.9)**1.5,.06);put(8.62,boom(.9,120,32),.38);splash(8.64,.6,.08);[put(8.66+i*.05,chime(f,1.1),.05,(i-1)/2) for i,f in enumerate((587,698,880))]
for i in range(8):put(9.14+i*.14,whoosh(.2,500,2400,.3),.035);plop(9.62+i*.10,.05,.9+.07*(i%4),rs.rand()-.5)
x=T(.95);put(10.35,bp(nz(.95),250,2200)*hold(x,.1,.4)*(1-.5*x),.09);put(10.5,np.sin(2*np.pi*np.cumsum(440-260*x/.95)/SR)*hold(x,.05,.3),.035)
# ---- far out at sea
put(11.55,boom(1.6,65,24),.32)
for a in(12.05,12.75):q=T(.34);put(a,bp(nz(.34),500,2800)*hold(q,.10,.08),.09)
put(13.1,roar(.8,40,.5),.10);put(13.55,boom(1.0,80,26),.36);put(13.55,chord(.9,(73.4,110,156))*hold(T(.9),.03,.4),.10)
flap(14.42,.22);put(14.62,boom(1.1,100,26),.42);flap(15.0,.12);put(14.6,roar(.6,70),.10)
for i in range(3):put(15.35+i*.33,bp(nz(.05),900,4500)*env(T(.05),.001,.012),.08);thud(15.35+i*.33,.08,.8)
put(16.1,roar(.5,58),.12)
# ---- nobody
put(16.58,chime(440,1.6),.04);creak(16.7,.5,70,.03,.2);put(17.95,chime(349,1.8),.04);wood(17.98,.07);[tick(18.3+i*.07,.025,1800,-.4) for i in range(4)];put(19.0,chime(587,1.2),.045);put(19.9,chime(440,1.2),.03)
munch(21.50,.13);munch(21.72,.10);munch(21.94,.08);x=T(.22);put(22.22,np.sin(2*np.pi*np.cumsum(260-150*x/.22)/SR)*hold(x,.03,.05),.07)# and swallow
for i in range(4):tick(22.36+i*.18,.05,700+60*i,(i%2)-.5)
put(23.1,whoosh(1.3,90,500,.5),.05);[put(23.3+i*.38,chime(1900+i*110,.12),.012,.5) for i in range(3)]
x=T(.42);ph=np.cumsum(118*(1+.16*np.sin(2*np.pi*23*x))*(1-.25*x/.42))/SR;put(24.72,bp((ph%1)*2-1,120,1100)*hold(x,.02,.10),.16)# the burp
[tick(25.75+i*.08,.03,1800,.5-i*.07) for i in range(12)];put(27.60,boom(1.8,80,24),.46);put(27.60,chord(1.5,(73.4,110,156,208))*hold(T(1.5),.03,.7),.13)
flap(28.7,.13);put(28.95,whoosh(.62,80,1400,.9),.20);put(29.55,boom(1.5,120,24),.60);splash(29.57,1.0,.15);[wood(29.6+i*.09,.09*(1-i/8),rs.rand()-.5) for i in range(6)];put(29.75,crowd(.5,1.35,5),.045)
x=T(.95);put(30.25,bp(nz(.95),200,2600)*(x/.95)**1.3*np.minimum(1,(.95-x)/.04),.22);put(30.4,roar(.8,38,.3)*(T(.8)/.8),.10)
# ---- fire
put(31.30,fire(1.6),.36);put(31.32,boom(1.2,90,28),.45);put(31.3,roar(1.4,66),.14);put(31.8,crowd(1.0,1.35,5),.06)
for i,a in enumerate((31.75,32.15,32.5,32.95,33.66)):put(a,fire(.6,100,1600),.16,(i%3-1)*.5);put(a,boom(.5,90,34),.20)
creak(33.66,.35,60,.06);put(34.3,fire(.9,500,4200),.07);put(34.3,hp(nz(.3),2500)*env(T(.3),.01,.08),.06);tick(35.38,.05,1100);tick(35.52,.05,1400);put(35.55,chime(880,.7),.035)
put(36.4,whoosh(.4,400,2600,.35),.10);thud(37.15,.15,1.2);plop(37.16,.05);put(37.45,growl(.6,46,3),.07);creak(38.0,.22,90,.04);put(38.02,boom(.4,75,40),.16)
put(38.82,fire(.75),.30);put(38.84,boom(.7,90,30),.30);put(39.5,hp(nz(.6),3000)*env(T(.6),.02,.16),.07)
creak(40.7,.6,44,.10);put(40.72,roar(.9,46,.6),.13);put(41.35,boom(.9,70,26),.28);[put(41.8+i*.35,whoosh(.33,150,900,.5),.05) for i in range(2)];put(42.8,chime(294,1.5),.045)
# ---- the long breath before
x=T(4.95);put(44.15,(fire(4.95,90,1700)+.5*bp(nz(4.95),1200,4000))*(.25+.75*(x/4.95)**1.5),.20);put(44.2,growl(2.0,40,4),.18);put(46.2,growl(2.9,44,5)*(.5+.5*T(2.9)/2.9),.17)
for i in range(6):heart(44.5+i*.78-(.03*i*i),.17+.012*i)
for i in range(4):step(46.33+i*.16,.08,-.6+i*.15)
put(47.0,boom(.7,80,34),.26);put(47.02,chord(1.9,(147,175,220))*(T(1.9)/1.9)**1.4*hold(T(1.9),.05,.05),.08)
# ---- one small sound in the silence
plop(50.64,.42);put(50.68,chime(880,1.5),.075);plop(50.95,.10,1.2)
press(51.45,(587,880));put(51.48,chord(.7,(294,440,587))*hold(T(.7),.03,.4),.06);put(51.5,chime(1175,1.2),.055)
put(52.1,whoosh(.84,300,3000,.92),.12);put(52.92,boom(.7,150,40),.36);pop(52.92,.22,1.1);put(53.0,roar(.4,92),.13);[put(52.96+i*.05,chime(1175-i*120,.3),.03) for i in range(4)]
plop(53.62,.36,.9,-.3);plop(54.10,.36,1.2,.3);put(53.66,chime(880,.9),.05);put(54.14,chime(1175,.9),.05)
press(54.95,(698,1047));put(54.98,chord(.8,(349,440,587))*hold(T(.8),.03,.4),.07);put(55.02,crowd(.4,1.25,5),.05);[plop(55.1+i*.07,.06,.8+.12*i,(i-2)*.3) for i in range(5)]
put(55.44,whoosh(.38,400,3000,.9),.12);put(55.80,boom(.5,160,44),.32);put(55.80,bp(nz(.25),900,5000)*env(T(.25),.002,.05),.20);put(55.86,roar(.25,95),.09)
put(56.15,whoosh(.44,600,4500,.9),.12);put(56.58,boom(.6,140,42),.34);put(56.58,iron(392,.6),.12);[put(56.6+i*.045,iron(1760+rs.rand()*1500,.4),.05,rs.rand()*1.2-.6) for i in range(8)]
slide(57.1,1.0,1175,294,.05);put(57.15,whoosh(1.0,80,900,.92),.18);put(58.14,boom(1.6,150,24),.64);put(58.14,bp(nz(.5),150,2600)*env(T(.5),.002,.09),.22);put(58.3,roar(.3,80),.10)
for i in range(5):put(58.72+i*.165,whoosh(.16,300,1700,.5),.06,(i%2)*.8-.4);creak(58.72+i*.165,.1,110,.04)
# ---- food falls on everything
put(59.9,crowd(1.3,1.25,5),.07);put(59.75,chord(2.6,(294,349,440,587))*hold(T(2.6),.3,.8),.05)
for i in range(30):plop(59.95+i*.082,.045+.02*rs.rand(),.7+rs.rand()*.8,rs.rand()*1.4-.7)
for i in range(5):put(61.65+i*.17,hp(nz(.5),2200)*env(T(.5),.01,.13),.09,(i%3-1)*.6)
for k in range(15):munch(62.85+k*.157,.07+.02*(k%2));
for a in(62.8,63.66,64.22):put(a,roar(.3,74,.5),.07)
for i in range(3):x=T(.4);put((62.9,63.7,64.3)[i],np.sin(2*np.pi*np.cumsum((120+40*i)+70*x/.4)/SR)*hold(x,.05,.1),.07)
x=T(.3);ph=np.cumsum(88*(1+.18*np.sin(2*np.pi*19*x)))/SR;put(65.88,bp((ph%1)*2-1,90,900)*hold(x,.02,.08),.14);put(65.9,boom(.5,90,44),.14)
for i in range(3):flap(66.6+i*.48,.12);thud(66.95+i*.48,.13,.7)
# ---- up he goes, and down
a=68.15
while a<70.45:flap(a,.17);a+=.48-.25*(a-68.15)/2.3
slide(68.2,2.1,196,587,.035);put(70.0,chime(1175,.4),.03)
slide(70.55,.78,1175,220,.06);put(70.5,whoosh(.85,80,1000,.93),.22);put(71.35,boom(2.0,150,22),.74);put(71.35,bp(nz(.9),150,3200)*env(T(.9),.002,.14),.26);splash(71.4,1.0,.16);[plop(71.6+i*.085,.07,.7+rs.rand()*.7,rs.rand()*1.4-.7) for i in range(13)]
put(72.3,crowd(.7,1.25,5),.05)
for a in(73.05,74.9):x=T(.9);ph=np.cumsum(52*(1+.25*np.sin(2*np.pi*14*x)))/SR;put(a,bp((ph%1)*2-1,80,800)*hold(x,.25,.2),.10 if a<74 else .05);y=T(.6);put(a+1.0,np.sin(2*np.pi*np.cumsum(880-180*y/.6)/SR)*hold(y,.15,.25),.014)
# ---- our dragon
put(76.1,crowd(.8,1.25,5),.05);put(76.1,chime(587,1.2),.05);put(76.25,chime(880,1.2),.05);put(76.3,roar(.5,104,.4),.06)
for i in range(3):flap(77.1+i*.48,.13)
put(77.05,bp(nz(1.4),300,1600)*hold(T(1.4),.2,.3),.05);put(77.5,crowd(.5,1.7,4),.03)
pop(78.75,.07,1.2);tick(78.95,.05,900);put(79.95,chime(587,1.3),.05);put(80.4,chime(440,1.3),.04)
x=T(.85);put(81.72,growl(.85,58,7)*(.6+.4*np.sin(2*np.pi*5*x)),.24);put(81.75,boom(.8,62,34),.20)
creak(83.42,.35,52,.06);put(83.55,boom(1.1,80,24),.40);put(83.55,chord(.9,(73.4,110,156))*hold(T(.9),.03,.4),.10)
# ---- are you going to feed him
pop(84.55,.07,1);pop(84.7,.07,1.2);put(84.6,chime(784,.8),.045);put(84.75,chime(1175,.8),.045)
for i in range(5):tick(86.14+i*.838,.06,900);pop(86.15+i*.838,.05,1);put(86.17+i*.838,chime((587,880)[i%2],.5),.035)
put(86.3,growl(1.0,50,5),.16);put(87.3,boom(1.2,80,24),.36);put(88.5,roar(1.3,54,.8),.18);[heart(a,.13) for a in(87.9,88.6,89.25)];put(89.4,whoosh(.55,300,3000,.9),.10)
L=L[:N]
# ---- the music (../level-zero/audio/music.mp3, not kept in the repo). it repeats itself every 51.1156 s, so the end is joined on from one round earlier. muffled while it is dark, gone for the plop
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../level-zero/audio/music.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype(float)[int(.94*SR):]
a,k,q=int(70*SR),int(.25*SR),int(51.1156*SR);w=np.linspace(0,1,k)[:,None];M=np.concatenate([m[:a],m[a:a+k]*np.cos(w*np.pi/2)**2+m[a-q:a-q+k]*np.sin(w*np.pi/2)**2,m[a-q+k:]])[:N];assert len(M)==N,len(M)
t=T(D);dark=np.interp(t,[0,10.4,11.6,54.9,55.6,73.2,74,75.9,76.4,81.4,82.6,84.3,85],[0,0,1,1,0,0,.6,.6,0,0,1,1,.3]);M=M*(1-dark[:,None])+np.stack([lp(M[:,i],700) for i in(0,1)],1)*dark[:,None]*1.2
M*=np.interp(t,[0,22.1,22.6,25.2,25.7,26.9,27.6,44.0,49.0,49.3,51.3,52.0,70.5,71.0,72.0,72.6,D],[1,1,.5,.5,.25,.25,1,1,1.1,0,0,1,1,.3,.3,1,1])[:,None];L+=M/np.sqrt((m**2).mean())*MUSIC
# the voice: one level for all four takes, nothing else is done to it
V=np.zeros(N);n=min(N,len(v));V[:n]=v[:n];V*=10**(-2.6/20)
e=lp(np.abs(V),6);e=np.clip(e/(.22*e.max()),0,1);L*=(1-.45*e)[:,None]*.62
f=np.ones(N);k=int(.10*SR);f[-k:]=np.linspace(1,0,k)
# a soft ceiling on everything but the voice, so the voice itself is never turned down
from scipy.ndimage import minimum_filter1d,uniform_filter1d
C=.70;room=np.maximum(C-np.abs(V),.04);g=np.minimum(1,room/np.maximum(np.abs(L).max(1),1e-9));g=uniform_filter1d(minimum_filter1d(g,int(.012*SR)),int(.010*SR));L*=g[:,None];X=(L+V[:,None])*f[:,None]
print('lowest gain of the rest',g.min().round(2),'peak',np.abs(X).max().round(3),'voice peak',np.abs(V).max().round(3))
sf.write('audio/mix.wav',X,SR,subtype='PCM_16');sf.write('audio/voice_level.wav',V,SR,subtype='PCM_16');sf.write('audio/rest.wav',L,SR,subtype='PCM_16')
