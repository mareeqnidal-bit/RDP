# makes every sound from noise and tones, places each on the second it is seen, and mixes it quietly under the voice
# run in lord-of-war/, writes audio/mix.wav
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
def horn(t,d,f,g,p=0):# a war horn: brass that opens up
    x=T(d);o=0
    for k in(.997,1,1.004,1.5):ph=np.cumsum(f*k*(1+.004*np.sin(2*np.pi*5*x)*np.minimum(1,x)))/SR;o=o+((ph%1)*2-1)*(.6 if k==1.5 else 1)
    a=np.minimum(1,x/.25);put(t,(lp(o,420)*(1-a*.5)+bp(o,200,1500)*a*.7)*hold(x,.12,.35),g,p)
def drum(t,g,f=1,p=0):put(t,boom(.55,105*f,48*f),g,p);put(t,bp(nz(.1),150,900)*env(T(.1),.002,.025),g*.5,p)
def march(t,g,p=0):[put(t+rs.rand()*.05,bp(nz(.12),120,1100)*env(T(.12),.004,.03),g*(.5+.5*rs.rand()),rs.rand()*1.6-.8) for _ in range(5)];put(t,boom(.3,80,42),g*1.2,p)
def clash(t,g,p=0):put(t,iron(1400+rs.rand()*1500,.5)+hp(nz(.5),3000)*env(T(.5),.001,.03)*.6,g,p)
def zip_(t,g,p=0,d=.3):put(t,whoosh(d,1200,6500,.35),g,p)
def twang(t,g,p=0):x=T(.35);put(t,np.sin(2*np.pi*np.cumsum(150+60*np.exp(-x*20))/SR)*env(x,.002,.08)+bp(nz(.35),800,3500)*env(x,.001,.015)*.5,g,p)
def magic(t,d,g,fs):put(t,chord(d,fs)*hold(T(d),.04,d*.6),g);put(t,hp(nz(d),4000)*np.exp(-T(d)*4/d),g*.35)
def rubble(t,g,n=14,d=.9):[put(t+(i/n)**1.3*d,bp(nz(.14),150,1900)*env(T(.14),.002,.035)+boom(.14,130,70)*.5,g*(1-.6*i/n),rs.rand()*1.4-.7) for i in range(n)]
# ---- the place: wind in the field, the tread of an army, a low hum
t=T(D);w=bp(bed(),180,800);w/=np.abs(w).max();w*=.045*(.55+.45*np.sin(t*.7)*np.sin(t*.43+1))*np.interp(t,[0,28.7,28.9,29.4,34.2,34.6,36.3,36.5,90],[.6,.6,1.6,1,.6,1.1,1.1,.5,.6])
r=lp(bed(),110);r/=np.abs(r).max();m=np.interp(t,[0,3.6,3.9,12.4,12.9,15.8,16,20.8,21,24.2,28,31.2,32,34.2,34.8,36.3,36.5,38.9,39.5,40.5,51.9,52.5,58.9,62,62.2,65.8,66.3,71.9,74.5,76.3,76.5,80.5,81.2,82.2,82.4,83.9,84.3,90],[1,1,.1,.1,.9,.8,0,0,.9,.9,.4,.9,1.3,1.3,.3,.2,0,.9,.2,.1,.1,1,.8,.8,.2,.2,1,1,.5,.3,0,0,1,1,.1,.1,.8,1.2])
L[:N,0]+=w+r*.20*m;L[:N,1]+=np.roll(w,5000)+r*.20*m
# ---- the army, and me
horn(.05,1.7,73.4,.17);drum(.05,.30);[march(.45+i*.39,.075) for i in range(5)];put(2.44,whoosh(.5,100,1200,.4),.10);drum(2.5,.30,.8);[march(2.75+i*.32,.09) for i in range(3)]
put(3.72,chime(294,1.3),.045);put(4.5,chime(440,1.2),.035);tick(4.98,.04,700)
press(6.10,(587,880));put(6.66,whoosh(.32,400,3000,.9),.11);thud(6.96,.26);rubble(7.0,.05,6,.3);clash(7.2,.045,.4);put(7.2,chime(880,.8),.04)
press(8.34,(784,1175));creak(8.84,.42,120,.04,.3);twang(9.34,.17,.3);zip_(9.36,.09,.5);put(9.38,chime(1175,.7),.035)
press(9.96,(698,1047));put(10.28,lp(nz(1.0),260)*hold(T(1.0),.1,.5),.26);rubble(10.35,.07,10,.6);put(10.55,boom(1.3,80,24),.40);put(10.72,growl(.55,42,3),.13)
press(12.0,(587,698));[pop(12.0+i*.145,.05,.7+.5*(i%2)) for i in range(3)];put(12.46,boom(1.4,70,24),.36);magic(12.46,1.5,.11,(73.4,110,147,175));put(12.5,fire(1.3,200,3000),.09)
for i in range(6):march(14.1+i*.27,.06);
put(14.32,boom(.8,90,30),.22);put(14.35,chime(440,1.2),.05);put(14.95,fire(.7,300,3500),.06)
for K,f in zip((16.05,16.32,16.58,16.84),(587,698,880,1175)):tick(K,.08,900);pop(K+.02,.07,.9);put(K+.02,chime(f,.9),.055)
put(17.1,whoosh(.6,300,4000,.9),.11);put(17.7,boom(1.3,130,30),.38);magic(17.7,1.7,.12,(294,440,587,880));clash(18.02,.05,.3);horn(17.75,1.1,147,.06)
magic(19.0,1.5,.08,(294,440,587));[clash(19.7+i*.045,.028,i/4-1) for i in range(8)];put(19.02,chime(1175,1.2),.05)
# ---- drums before the night
for i in range(8):drum(20.95+i*.42,.34 if i%2==0 else .22,1 if i%2==0 else 1.25,(-.2,.2)[i%2]);march(20.95+i*.42,.11);march(21.16+i*.42,.06)
horn(20.95,1.5,73.4,.20);horn(22.5,1.6,87.3,.16);put(23.12,boom(1.6,70,22),.50);put(23.2,growl(.9,34,3),.15);put(23.1,chord(1.1,(73.4,110,156))*hold(T(1.1),.05,.6),.11)
# ---- last night
horn(24.5,1.3,73.4,.06);[march(24.5+i*.45,.04) for i in range(3)]
put(26.45,whoosh(.35,500,3500,.6),.07);put(26.72,chime(880,1.0),.055);put(26.74,iron(tune(1175),.9),.035)
x=T(.4);put(27.42,np.sin(2*np.pi*np.cumsum(330-150*x/.4)/SR)*hold(x,.02,.1),.05);tick(27.5,.05,420);tick(28.3,.03,500);[put(28.98+i*.11,chime(2400,.08),.016,.5) for i in range(3)]
put(30.1,whoosh(.25,300,2200,.6),.06);put(30.33,iron(tune(587),1.0),.09);tick(30.33,.06,700)
x=T(1.3);put(31.24,lp(nz(1.3),170)*(x/1.3)**.6*hold(x,.1,.1)*(.7+.3*np.sin(x*50)),.34);[tick(31.5+rs.rand()*.8,.03,900+rs.rand()*900,rs.rand()-.5) for i in range(14)]
put(32.42,crowd(1.9,.62,5),.11);x=T(1.85);put(32.4,lp(nz(1.85),320)*(.4+.6*x/1.85)*hold(x,.1,.05),.28);[march(32.45+i*.17,.10+.004*i) for i in range(11)];horn(32.42,1.4,87.3,.10)
put(34.26,bp(nz(.7),100,900)*np.exp(-T(.7)*5),.12)
for i in range(3):heart(34.75+i*.55,.17-.02*i)
# the ding
for a,g in((36.40,.13),):put(a,bell(tune(1175),2.6),g);put(a+.11,bell(tune(1760),2.4),g*.8)
# ---- a light in the sky
slide(37.15,1.15,1175,587,.022);put(37.1,chord(1.9,(294,440,587,880))*hold(T(1.9),.5,.6),.07);put(38.36,boom(.5,110,50),.16);put(38.38,chime(880,1.2),.055);[put(38.45+i*.07,chime(1175+i*200,.5),.018,rs.rand()-.5) for i in range(5)]
[march(38.95+i*.15,.09*(1-i*.15)) for i in range(4)];thud(39.35,.20,.8);clash(39.4,.035,-.3);put(39.5,crowd(.7,.7,4),.025);[pop(39.8+i*.13,.06,1+.25*i,(i-1)*.4) for i in range(3)]
# ---- somebody subscribed
press(41.18,(587,880));put(41.62,whoosh(.6,300,3800,.92),.17);put(42.20,boom(1.1,120,28),.48);rubble(42.22,.10,9,.5);clash(42.24,.05,.3)
for i in range(22):a=43.18+i*.042;put(a,boom(.35,110,45),.16*(.6+.4*rs.rand()),rs.rand()*1.6-.8);clash(a+.02,.022,rs.rand()*1.6-.8)
put(43.7,crowd(.45,.75,4),.06)
press(44.56,(784,1175))
for i in range(34):a=44.9+i*.028;zip_(a,.035+.02*rs.rand(),rs.rand()*1.8-.9,.35)
for i in range(6):twang(44.9+i*.07,.05,rs.rand()-.5)
put(45.6,whoosh(.6,700,5000,.6),.12)
for i in range(24):a=46.02+i*.022;put(a,bp(nz(.09),200,1800)*env(T(.09),.001,.018),.08*(.5+.5*rs.rand()),rs.rand()*1.8-.9)
put(46.1,crowd(.35,.8,4),.05)
press(46.96,(698,1047));put(47.2,lp(nz(.5),150)*hold(T(.5),.15,.1),.18)
for a in(47.62,48.45):put(a,boom(1.5,90,22),.62);rubble(a+.03,.09,9,.6)
put(48.86,whoosh(.38,100,1400,.8),.16);put(49.22,boom(1.0,130,30),.60);wood(49.23,.22);rubble(49.26,.12,8,.4);slide(49.4,.8,330,1175,.03);put(49.3,whoosh(.9,300,2600,.3),.08)
slide(49.82,.42,1175,392,.03);splash(50.26,1.2,.26);put(50.27,boom(.7,100,34),.28)
press(51.5,(587,698));[pop(51.5+i*.145,.05,.7+.5*(i%2)) for i in range(3)]
x=T(.75);put(51.95,chord(.75,(147,175,220))*(1-x/.75)*hold(x,.02,.1),.06);put(52.0,whoosh(.7,80,900,.6),.16);put(52.55,boom(2.0,64,20),.50);put(52.78,chord(1.0,(73.4,78,110,156))*hold(T(1.0),.03,.6),.12);put(52.78,chime(1760,.5),.02)
for i in range(4):put(53.40+i*.43,boom(.7,75,28),.32);put(53.42+i*.43,iron(147,.5),.05)
put(53.3,fire(1.7,150,2600),.11);put(54.7,growl(.35,48,4),.06)
put(55.3,crowd(1.9,1.1,8),.11);[march(55.55+i*.13,.095*(1-i*.05)) for i in range(12)];[clash(55.5+i*.16,.03,rs.rand()-.5) for i in range(4)]
# ---- the battle
horn(57.15,.8,110,.11);swirl(57.3,.62,.13);put(57.95,boom(1.3,130,26),.62);magic(57.95,.9,.16,(147,220,294,440));put(57.95,whoosh(.8,300,5000,.2),.18);put(58.05,crowd(.7,.95,6),.08);[clash(58.0+rs.rand()*.6,.04,rs.rand()-.5) for i in range(6)];[thud(58.6+i*.07,.10,.9,rs.rand()-.5) for i in range(5)]
put(58.98,crowd(1.4,.66,5),.13);[march(59.0+i*.12,.09) for i in range(12)];put(59.56,boom(.9,120,30),.44)
for i in range(18):clash(59.56+i*.052,.055*(.5+.5*rs.rand()),rs.rand()*1.4-.7)
for i in range(7):thud(59.6+i*.13,.13,1+.3*rs.rand(),rs.rand()-.5);zip_(59.1+i*.18,.03,rs.rand()-.5)
put(60.5,growl(.7,40,4),.18);put(60.85,whoosh(.36,80,900,.85),.16);put(61.2,boom(2.0,110,20),.78);put(61.2,bp(nz(.8),120,2200)*env(T(.8),.002,.12),.26);rubble(61.25,.12,14,.8);put(61.3,crowd(.6,1.0,6),.07)
for K,f,q in((62.72,392,.20),(63.5,587,.0)):
    put(K-.17,whoosh(.18,400,2600,.8),.09);put(K,boom(.4,160,60),.26)
    if q:put(K,iron(f,1.5),q)
    else:wood(K,.26);put(K,bell(620,.15),.10)
    slide(K+.06,.42,440,1175,.03)
# ---- we were winning, until
put(64.6,crowd(1.1,1.2,5),.07);put(64.58,chime(587,1.0),.05);put(64.7,chime(880,1.0),.05)
x=T(1.5);put(65.9,lp(nz(1.5),190)*hold(x,.25,.3)*(.7+.3*np.sin(x*43)),.40);rubble(66.0,.10,16,1.2);put(66.3,growl(1.0,32,3),.24);put(67.05,boom(1.5,70,20),.50);horn(66.1,1.1,73.4,.09)
put(67.5,chord(1.3,(73.4,110,156))*hold(T(1.3),.1,.5),.09);put(67.8,growl(.5,58,6),.05);put(68.2,boom(.7,60,26),.20)
put(68.75,whoosh(.9,70,700,.8),.15);tick(69.5,.05,300);put(69.78,boom(1.8,120,22),.76);put(69.78,bp(nz(.9),150,2600)*env(T(.9),.002,.14),.30);rubble(69.82,.17,20,1.1);put(69.95,crowd(.35,1.35,5),.05)
for K,f in zip((70.75,71.1,71.45,71.8),(587,698,880,1175)):tick(K,.09,900);pop(K+.02,.08,.9);put(K+.02,chime(f,1.2),.065)
x=T(.85);put(71.9,bp(nz(.85),300,4000)*(x/.85)**2,.13);put(72.74,boom(2.2,140,20),.72);put(72.74,hp(nz(1.3),1500)*env(T(1.3),.001,.22)*(rs.rand(int(1.3*SR))>.5),.26);magic(72.8,1.0,.10,(294,440,587,880))
put(73.5,chord(1.2,(294,440,587,880,1175))*(T(1.2)/1.2),.10);put(73.7,whoosh(1.0,200,3500,.93),.18);put(74.72,boom(1.8,140,24),.74);magic(74.72,1.4,.13,(147,294,440,587));rubble(74.76,.10,10,.5)
put(75.2,growl(.5,56,9),.10);put(75.35,whoosh(.6,100,1100,.85),.10);put(75.98,boom(1.1,120,30),.52);put(75.98,iron(98,1.6),.20);clash(76.0,.10);rubble(76.02,.08,8,.4)
put(76.45,crowd(1.0,1.2,5),.09);[put(76.44+i*.07,chime(f,1.2),.05,(i-1.5)*.3) for i,f in enumerate((587,698,880,1175))];horn(76.45,.9,147,.06)
magic(77.05,1.6,.06,(294,440,587));put(77.52,chime(1175,1.4),.05)
for i in range(9):pop(78.95+i*.16,.045,.9+.06*i,(i%3-1)*.5);put(78.97+i*.16,chime((587,698,880)[i%3],.4),.022,(i%3-1)*.5)
for i in range(4):drum(80.9+i*.42,.36,1);march(80.9+i*.42,.12);march(81.11+i*.42,.07)
horn(80.75,1.4,73.4,.15);put(81.3,growl(.8,34,3),.14)
magic(82.3,1.5,.07,(294,440,587,880));put(82.35,boom(.7,100,36),.22);clash(82.6,.03,.3);tick(83.0,.04,800)
# ---- pick one
for i in range(4):pop(84.1+i*.12,.06,.9+.1*i);put(84.12+i*.12,chime((587,698,880,1175)[i],.6),.035)
for i in range(1,10):a=84.32+i*.62;tick(a,.055,900);pop(a+.01,.05,1);put(a+.02,chime((587,880,698,1047)[i%4],.5),.035)
for i in range(14):march(84.3+i*.4,.035+.007*i)
for i in range(7):drum(87.2+i*.4,.14+.03*i,1)
horn(88.2,1.7,73.4,.15);put(89.45,whoosh(.5,200,3000,.92),.11)
L=L[:N]
# ---- the music (../level-zero/audio/music.mp3, not kept in the repo). it repeats itself every 51.1156 s, so the end is joined on from one round earlier. muffled while it is dark, gone for the ding
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../level-zero/audio/music.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype(float)[int(.94*SR):]
a,k,q=int(70*SR),int(.25*SR),int(51.1156*SR);w=np.linspace(0,1,k)[:,None];M=np.concatenate([m[:a],m[a:a+k]*np.cos(w*np.pi/2)**2+m[a-q:a-q+k]*np.sin(w*np.pi/2)**2,m[a-q+k:]])[:N];assert len(M)==N,len(M)
t=T(D);dark=np.interp(t,[0,3.6,4,12.4,12.7,15.7,16,20.8,21.2,31,36.4,37.2,38.6,38.9,39.4,40.5,41,51.9,52.3,58.8,59.2,65.7,66.4,74.5,74.8,80.5,81,82.2,82.5,90],[.5,.5,0,0,1,.8,0,0,.5,.8,.8,.8,.4,.8,.8,.3,0,0,1,.8,0,0,1,.6,0,0,1,.8,0,0]);M=M*(1-dark[:,None])+np.stack([lp(M[:,i],700) for i in(0,1)],1)*dark[:,None]*1.2
M*=np.interp(t,[0,27.2,27.5,28.8,29.0,29.4,29.8,31.2,32.4,34.2,34.5,36.2,36.35,37.0,38.3,40.5,51.8,52.3,53,62,65.6,66.2,69.7,69.9,70.6,72.6,72.9,74.7,D],[1,1,.35,.35,.12,.12,.8,.8,1,1,.15,.10,0,0,.7,1,1,.3,.9,1.15,1.1,.5,.6,.2,.7,1,.5,1.2,1.1])[:,None];L+=M/np.sqrt((m**2).mean())*MUSIC
# the voice: one level for all four takes, nothing else is done to it
V=np.zeros(N);n=min(N,len(v));V[:n]=v[:n];V*=10**(2.0/20)
e=lp(np.abs(V),6);e=np.clip(e/(.22*e.max()),0,1);L*=(1-.45*e)[:,None]*.55
f=np.ones(N);k=int(.10*SR);f[-k:]=np.linspace(1,0,k)
# a soft ceiling on everything but the voice, so the voice itself is never turned down
from scipy.ndimage import minimum_filter1d,uniform_filter1d
C=.70;room=np.maximum(C-np.abs(V),.04);g=np.minimum(1,room/np.maximum(np.abs(L).max(1),1e-9));g=uniform_filter1d(minimum_filter1d(g,int(.012*SR)),int(.010*SR));L*=g[:,None];X=(L+V[:,None])*f[:,None]
print('lowest gain of the rest',g.min().round(2),'peak',np.abs(X).max().round(3),'voice peak',np.abs(V).max().round(3))
sf.write('audio/mix.wav',X,SR,subtype='PCM_16');sf.write('audio/voice_level.wav',V,SR,subtype='PCM_16');sf.write('audio/rest.wav',L,SR,subtype='PCM_16')
