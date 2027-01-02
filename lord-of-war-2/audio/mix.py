# makes every sound from noise and tones, places each on the second it is seen, and mixes it quietly under the voice
# run in lord-of-war-2/, writes audio/mix.wav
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
t=T(D);w=bp(bed(),180,800);w/=np.abs(w).max();w*=.045*(.55+.45*np.sin(t*.7)*np.sin(t*.43+1))*np.interp(t,[0,6.8,7,30.3,30.8,31.5,32,90],[.8,.8,.5,.5,1.6,1.6,.7,.8])
r=lp(bed(),110);r/=np.abs(r).max();m=np.interp(t,[0,5.3,5.6,6.8,7,18.8,19,20.6,20.8,22.3,22.6,30.3,31.6,40,40.3,41.5,41.7,47.6,50.3,50.5,53,55.4,55.6,61,61.3,62.3,62.5,68.2,70.3,70.5,73,73.2,74.1,74.3,79.6,80,82,82.2,84,90],[1,1,.4,.4,.05,.05,.4,.4,1.2,1.2,0,0,1,1,.2,.2,1,1,.9,.2,.1,.1,1.2,1.2,.3,.3,1,1,.8,.3,.3,1,1,.3,.3,1,1.2,0,.7,1.3])
L[:N,0]+=w+r*.20*m;L[:N,1]+=np.roll(w,5000)+r*.20*m
# ---- the army came back
horn(.02,1.7,73.4,.18);drum(.03,.34);[march(.4+i*.31,.085) for i in range(5)]
horn(2.0,1.6,87.3,.13);put(2.02,whoosh(.5,100,1200,.4),.10);[drum(2.3+i*.55,.28,.9) for i in range(3)];[march(2.2+i*.24,.08) for i in range(7)]
for a in(2.2,2.7):put(a,whoosh(1.0,120,1800,.9),.08,(a-2.45)*1.6);
for a in(3.2,3.8):put(a,boom(.7,100,30),.22)
put(3.86,iron(98,1.2),.12);clash(4.0,.05,.3);put(3.9,growl(.6,40,4),.09)
put(4.74,whoosh(.3,400,3000,.5),.08);put(4.72,fire(.75,200,3200),.13);put(4.74,boom(.7,80,30),.24)
put(5.84,whoosh(.42,120,2600,.92),.17);put(6.24,boom(1.5,120,24),.60);put(6.24,iron(110,1.5),.15);rubble(6.27,.08,8,.4);[put(6.3+i*.05,bell(360+i*70,.12),.02,.4) for i in range(4)]
for i in range(5):thud(7.22+.07*i,.13,1.1,(i-2)*.35);put(7.24+.07*i,chime((587,698,880,1047,1175)[i],.6),.035,(i-2)*.3)
put(7.45,crowd(.45,.95,5),.05)
# ---- seventy two, ninety five, sixteen, six
press(8.78,(587,880));
for i in range(20):a=9.48+i*.032;put(a,boom(.3,110,45),.14*(.6+.4*rs.rand()),rs.rand()*1.6-.8);clash(a+.02,.020,rs.rand()*1.6-.8)
put(9.80,boom(.6,120,40),.18);put(9.80,chime(880,1.0),.05);[clash(10.3+i*.02,.035,rs.rand()*1.4-.7) for i in range(7)];put(10.3,crowd(.5,.7,4),.07)
press(11.78,(784,1175));[thud(12.26+i*.045,.07,1.3,rs.rand()*1.4-.7) for i in range(10)];put(12.60,boom(.6,120,40),.16);put(12.60,chime(1047,1.0),.05);put(12.98,bp(nz(.35),150,700)*hold(T(.35),.05,.1),.05)
for i in range(16):zip_(13.36+i*.018,.04,rs.rand()*1.6-.8,.35)
for i in range(5):twang(13.35+i*.035,.06,rs.rand()-.5)
press(14.74,(698,1047));put(14.8,lp(nz(1.5),190)*hold(T(1.5),.15,.4),.36);rubble(15.15,.10,14,.8);put(15.5,boom(1.5,90,22),.52);put(15.62,chime(1175,1.0),.05);put(16.15,growl(.5,44,4),.14);put(16.3,boom(1.0,80,24),.34)
put(16.76,whoosh(.35,300,4000,.8),.10)
for i in range(6):a=17.0+.11*i;put(a,boom(.5,130,40),.20,(i-2.5)*.3);put(a+.01,chime((294,440,587,698,880,1175)[i],1.2),.05,(i-2.5)*.25)
magic(17.62,1.2,.11,(147,294,440,587));horn(17.66,1.0,147,.06);clash(17.68,.05)
# ---- both sides
horn(18.95,1.5,147,.10);horn(19.0,1.4,220,.05);[drum(18.95+i*.42,.26,1.1) for i in range(4)];put(19.1,crowd(1.5,.75,4),.11);[clash(19.1+i*.16,.03,rs.rand()*1.4-.7) for i in range(8)]
horn(20.72,1.6,73.4,.20);[drum(20.8+i*.42,.36,.9) for i in range(4)];[march(20.8+i*.21,.11) for i in range(8)];put(21.3,growl(.9,36,3),.14)
# ---- two new powers
for K,f,p in((23.32,784,-.3),(23.6,1175,.3)):put(K-.22,whoosh(.25,300,2600,.85),.07,p);thud(K,.16,1.2,p);put(K,chime(f,1.0),.055,p)
press(24.86,(587,784));put(25.2,whoosh(.32,150,2400,.9),.14);put(25.50,boom(1.3,120,26),.46);put(25.50,iron(147,1.4),.15);put(25.52,fire(.8,300,3500),.07);magic(25.55,.8,.05,(147,220,294))
press(27.08,(880,1175));swirl(27.46,.6,.07);[put(27.5+i*.07,chime(f,1.0),.04,(i%3-1)*.5) for i,f in enumerate((587,698,880,1047,1175,1397,1760))];magic(28.05,.9,.07,(294,440,587,880));put(28.25,bell(tune(1760),1.3),.05)
put(28.8,chord(1.4,(147,294,440))*hold(T(1.4),.05,.6),.05);put(29.35,whoosh(.2,200,1500,.5),.04)
# ---- quiet, then their king
x=T(1.0);put(30.45,bp(nz(1.0),250,800)*hold(x,.3,.4),.05);[put(30.5+i*.42,bp(nz(.08),800,3000)*env(T(.08),.004,.02),.03,i*.5-.5) for i in range(3)];[heart(30.62+i*.52,.16) for i in range(2)]
put(31.72,lp(nz(1.2),170)*hold(T(1.2),.15,.3)*(.7+.3*np.sin(T(1.2)*43)),.44);rubble(31.8,.11,14,.9);horn(31.72,1.3,73.4,.13);put(32.55,boom(1.5,80,20),.52);put(32.56,fire(.7,150,2600),.08)
put(33.05,whoosh(.8,70,800,.6),.16);put(33.35,iron(73.4,1.4),.09);put(34.05,whoosh(.3,300,3000,.8),.10);put(34.14,boom(1.6,110,22),.60);put(34.14,fire(1.35,100,3000),.26);put(34.3,roar(1.1,46,.9),.20)
for a in(35.98,36.79):put(a,boom(1.6,90,20),.68);rubble(a+.04,.10,9,.6)
put(35.7,growl(1.6,32,3),.10)
horn(37.5,1.5,87.3,.15);put(37.55,crowd(2.2,.60,5),.13);[march(37.6+i*.13,.10) for i in range(18)]
for i in range(5):put(37.7+i*.38,whoosh(.75,120,2200,.92),.10,(i-2)*.35);put(38.45+i*.38,boom(1.0,120,28),.38,(i-2)*.3);put(38.46+i*.38,fire(.5,150,2600),.09,(i-2)*.3)
# ---- the battle goes wrong
for i in range(8):twang(40.45+i*.05,.07,rs.rand()-.5)
for i in range(34):zip_(40.5+i*.029,.045+.02*rs.rand(),rs.rand()*1.8-.9,.4)
for i in range(22):a=41.66+i*.05+rs.rand()*.02;put(a,iron(1900+rs.rand()*1400,.3),.05*(.5+.5*rs.rand()),rs.rand()*1.4-.7);tick(a,.03,1500,rs.rand()-.5)
put(42.62,growl(.4,60,8),.07)
horn(43.1,.7,147,.06);put(43.1,crowd(1.1,.85,5),.12);[march(43.15+i*.11,.08) for i in range(9)];put(44.15,boom(1.1,120,28),.50);[clash(44.0+i*.03,.05,rs.rand()*1.4-.7) for i in range(10)]
for i in range(4):put(44.46+i*.25,whoosh(.4,120,1500,.5),.11,(i-1.5)*.4);put(44.5+i*.25,boom(.5,110,36),.26,(i-1.5)*.4)
put(44.6,crowd(1.0,1.25,5),.06)
for i,K in enumerate((45.95,46.10,46.38,46.55,46.70,46.98,47.22)):put(K+.05,whoosh(.55,60,600,.7),.06);put(min(K+.6,47.72),boom(1.1,80,22),.42,(i%3-1)*.5);rubble(K+.62,.08,7,.4)
put(45.75,growl(1.2,34,3),.12)
# ---- the two knights
x=T(1.6);put(47.75,(bp(nz(1.6),120,2200)+lp(nz(1.6),150))*(x/1.6)**1.4*hold(x,.05,.05),.24);put(48.62,whoosh(.36,150,2000,.9),.14);put(48.98,boom(.9,130,30),.42);put(48.99,iron(147,.9),.09)
put(49.34,boom(1.4,120,26),.58);put(49.34,iron(220,1.5),.17);put(49.36,fire(1.05,120,3200),.30)
[put(49.7+i*.2,iron(294+rs.rand()*200,.5),.03) for i in range(4)]
swirl(50.55,.62,.10);magic(51.18,1.5,.15,(147,294,440,587));put(51.18,boom(.9,110,30),.34);[put(51.2+i*.06,chime(f,1.4),.04,(i%3-1)*.5) for i,f in enumerate((587,698,880,1047,1175,1397,1760))]
slide(51.66,.95,294,880,.03);put(51.7,whoosh(1.0,300,3600,.9),.12);put(52.6,boom(1.2,120,30),.40);put(52.6,bell(tune(880),1.8),.06)
put(53.1,chord(2.3,(294,440,587,880))*hold(T(2.3),.4,.8),.045);put(54.5,chime(1175,1.2),.025);x=T(.8);put(54.45,bp(nz(.8),500,2000)*hold(x,.25,.4),.025)
# ---- it will not hold
for i,a in enumerate((55.72,56.05,56.35,56.68,57.0,57.3)):put(a,boom(.9,120,30),.44,(i%3-1)*.4);put(a,bell(tune((440,587)[i%2]),.7),.07,(i%3-1)*.4);rubble(a+.02,.03,4,.2)
put(55.55,crowd(2.0,.60,6),.12);[march(55.6+i*.14,.07) for i in range(14)]
horn(57.66,1.5,73.4,.17);put(57.8,whoosh(1.3,60,800,.6),.16);put(57.8,fire(1.6,110,2600),.16);put(58.5,roar(.9,46,.9),.17);[drum(57.9+i*.33,.24+.04*i,.9) for i in range(5)]
put(59.72,whoosh(.5,80,1700,.93),.22);put(60.18,boom(2.2,130,18),.84);put(60.18,bp(nz(1.0),150,3000)*env(T(1.0),.002,.15),.28);put(60.18,bell(tune(294),2.0),.14);rubble(60.3,.06,8,.6)
def crack(t,g,p=0):[put(t+rs.rand()*.10,hp(nz(.05),2200)*env(T(.05),.001,.008)+bell(1800+rs.rand()*2400,.05)*.6,g*(.5+.5*rs.rand()),p+rs.rand()*.4-.2) for _ in range(6)]
for a,g in((61.25,.07),(61.62,.06),(61.98,.08)):crack(a,g)
heart(61.35,.14);heart(61.85,.16)
# ---- it is over
crack(62.45,.12);crack(62.62,.13,.3);crack(62.78,.15,-.3);crack(62.93,.16);put(63.08,boom(1.6,130,24),.62);put(63.08,hp(nz(1.1),2200)*env(T(1.1),.001,.20),.26)
for i in range(30):put(63.1+(i/30)**1.4*.8,bell(1500+rs.rand()*3200,.25),.035*(1-.7*i/30),rs.rand()*1.6-.8)
put(63.6,whoosh(1.4,200,4200,.93),.20);put(63.65,chord(1.35,(147,294,440,587))*(T(1.35)/1.35),.11);horn(63.65,1.1,147,.08)
put(65.02,boom(2.0,150,22),.80);magic(65.02,1.0,.16,(147,294,440,587));put(65.02,bp(nz(.9),150,3400)*env(T(.9),.002,.16),.26);[clash(65.02+i*.03,.06,rs.rand()*1.2-.6) for i in range(6)]
put(66.15,bp(nz(.8),120,700)*np.exp(-T(.8)*4),.08);tick(66.78,.05,300);put(66.9,growl(.45,40,3),.10)
for i in range(5):put(67.46+i*.155,growl(.19,58-3*i,1),.24-.02*i);put(67.46+i*.155,boom(.2,90,45),.16)
put(67.4,roar(.9,44,.8),.08)
put(68.28,whoosh(.36,100,2200,.9),.20);put(68.62,boom(1.6,130,20),.72);put(68.62,bp(nz(.9),150,2600)*env(T(.9),.002,.14),.28);rubble(68.66,.16,18,.9);wood(68.95,.16);thud(69.02,.18)
put(69.45,lp(nz(.9),260)*hold(T(.9),.1,.5),.14);put(69.5,growl(.7,30,2),.07)
put(69.5,fire(4.8,200,1800),.045)
put(70.45,bp(nz(.9),250,800)*hold(T(.9),.3,.4),.045);put(70.5,chime(294,1.4),.04);[step(71.24+i*.13,.05,.3) for i in range(4)];put(71.45,chime(440,1.2),.035);put(72.2,whoosh(.25,300,2200,.6),.05);put(72.50,iron(tune(587),1.1),.085);tick(72.5,.05,700)
put(73.1,boom(1.4,70,20),.44);horn(73.1,1.0,73.4,.13);put(73.15,growl(.9,33,3),.13)
for K,k in((74.62,(587,784)),(75.14,(880,1175)),(75.82,(587,880))):press(K,k)
put(76.42,whoosh(.32,200,3200,.9),.14);put(76.72,boom(1.3,130,28),.50);put(76.74,fire(.45,200,3200),.14);put(76.74,chord(.9,(147,220,294,440))*hold(T(.9),.01,.6),.09)
for i in range(4):drum(77.2+i*.42,.20+.03*i,1.1)
put(77.95,whoosh(.25,300,2400,.6),.06);put(78.22,iron(tune(880),1.4),.07);put(78.2,chord(1.5,(294,440,587))*hold(T(1.5),.03,.8),.07);horn(78.2,1.3,147,.06)
# ---- he swings
horn(79.72,1.5,73.4,.19);put(79.8,whoosh(1.2,60,800,.6),.16);put(79.8,fire(2.1,110,2800),.18);put(81.0,roar(1.0,46,1),.26);[drum(79.9+i*.3,.24+.03*i,.9) for i in range(6)];put(81.4,crowd(.65,.9,5),.06)
put(81.50,whoosh(.58,80,2400,.93),.30);put(82.05,boom(2.4,140,18),.82);put(82.05,bp(nz(.6),150,2400)*env(T(.6),.002,.10),.22)
# ---- wait for part three
put(82.85,whoosh(.3,200,3000,.9),.08);put(83.03,boom(.9,120,32),.34);put(83.05,chime(587,1.1),.045)
for i in range(3):pop(83.28+i*.12,.06,.9+.1*i);put(83.3+i*.12,chime((587,880,1175)[i],.6),.035)
for i in range(9):a=82.55+.7+.38+i*.72;tick(a,.055,900);pop(a+.01,.05,1);put(a+.02,chime((784,1175,880)[i%3],.5),.035)
for i in range(17):march(83.1+i*.4,.03+.005*i)
for i in range(7):drum(86.9+i*.42,.14+.03*i,1)
horn(87.9,1.9,73.4,.15);put(89.45,whoosh(.5,200,3000,.92),.10)
L=L[:N]
# ---- the music (../level-zero/audio/music.mp3, not kept in the repo). it repeats itself every 51.1156 s, so the end is joined on from one round earlier. muffled while it is dark, gone for the ding
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../level-zero/audio/music.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype(float)[int(.94*SR):]
a,k,q=int(70*SR),int(.25*SR),int(51.1156*SR);w=np.linspace(0,1,k)[:,None];M=np.concatenate([m[:a],m[a:a+k]*np.cos(w*np.pi/2)**2+m[a-q:a-q+k]*np.sin(w*np.pi/2)**2,m[a-q+k:]])[:N];assert len(M)==N,len(M)
t=T(D);dark=np.interp(t,[0,1.9,2.2,6.8,7.1,20.5,20.8,22.4,22.6,30.3,30.7,40,40.3,43,43.2,44.2,44.6,50.4,51,55.3,55.6,59.4,60.1,63.4,64.0,65,65.3,68.2,68.6,74.2,74.5,76.1,77.1,79.6,80,82.4,83,90],[.4,.4,.7,.7,0,0,.8,.8,0,0,1,.7,.2,.2,0,0,.7,.7,0,.1,.7,.7,1,1,0,0,1,1,1,1,.3,.5,0,.2,.9,.9,0,0]);M=M*(1-dark[:,None])+np.stack([lp(M[:,i],700) for i in(0,1)],1)*dark[:,None]*1.2
M*=np.interp(t,[0,30.3,30.6,31.5,32.5,40,45,52.5,53.2,55.3,55.7,60.1,60.3,62.3,62.7,63.5,64.9,65.1,66.1,67.3,68.6,70.3,70.6,73,73.3,77,78,81.9,82.05,82.6,83.1,D],[1.1,1.0,.15,.15,.9,1,1.1,1.1,.8,.8,1.1,1.1,.2,.25,.5,.9,1.2,.4,.4,.5,.8,.6,.45,.45,.7,1,1.15,1,0,.1,1.15,1.1])[:,None];L+=M/np.sqrt((m**2).mean())*MUSIC
# the voice: one level for all four takes, nothing else is done to it
V=np.zeros(N);n=min(N,len(v));V[:n]=v[:n];V*=10**(2.0/20)
e=lp(np.abs(V),6);e=np.clip(e/(.22*e.max()),0,1);L*=(1-.45*e)[:,None]*.55
f=np.ones(N);k=int(.10*SR);f[-k:]=np.linspace(1,0,k)
# a soft ceiling on everything but the voice, so the voice itself is never turned down
from scipy.ndimage import minimum_filter1d,uniform_filter1d
C=.70;room=np.maximum(C-np.abs(V),.04);g=np.minimum(1,room/np.maximum(np.abs(L).max(1),1e-9));g=uniform_filter1d(minimum_filter1d(g,int(.012*SR)),int(.010*SR));L*=g[:,None];X=(L+V[:,None])*f[:,None]
print('lowest gain of the rest',g.min().round(2),'peak',np.abs(X).max().round(3),'voice peak',np.abs(V).max().round(3))
sf.write('audio/mix.wav',X,SR,subtype='PCM_16');sf.write('audio/voice_level.wav',V,SR,subtype='PCM_16');sf.write('audio/rest.wav',L,SR,subtype='PCM_16')
