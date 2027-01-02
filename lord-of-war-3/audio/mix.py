# makes every sound from noise and tones, places each on the second it is seen, and mixes it quietly under the voice
# run in lord-of-war-3/, writes audio/mix.wav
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
t=T(D);w=bp(bed(),180,800);w/=np.abs(w).max();w*=.045*(.55+.45*np.sin(t*.7)*np.sin(t*.43+1))*np.interp(t,[0,29,31,38,39,59,61,62,62.4,66,68,90],[.8,.8,1.7,1.7,1,1,1.4,1.2,.4,.6,1.3,.9])
r=lp(bed(),110);r/=np.abs(r).max();m=np.interp(t,[0,1.9,2.1,6.2,6.5,20.6,20.8,24.8,26,29,30.9,31.3,32.5,36.8,37.4,38.8,42.4,44.2,50,52,55,55.2,57.3,59.4,59.6,60.9,61.2,68,69,71,76,81.4,81.6,82.4,86,90],[1,1,.4,.3,.05,.05,1.2,1,1,1,.4,.5,1,.4,.5,.6,1,.7,.9,.6,.5,2.2,1.2,1,1.3,.6,.1,.1,1,1.5,1.2,1.8,0,.7,1,1.3])
L[:N,0]+=w+r*.20*m;L[:N,1]+=np.roll(w,5000)+r*.20*m
def crack(t,g,p=0):[put(t+rs.rand()*.10,hp(nz(.05),2200)*env(T(.05),.001,.008)+bell(1800+rs.rand()*2400,.05)*.6,g*(.5+.5*rs.rand()),p+rs.rand()*.4-.2) for _ in range(6)]
def aura(t,d,g):x=T(d);put(t,(lp(nz(d),240)*1.2+bp(nz(d),300,1400)*.35*(.6+.4*np.sin(x*17+np.sin(x*7)))+chord(d,(36.7,55,73.4))*.5)*hold(x,min(.3,d*.3),min(.5,d*.4)),g)# his dark fire
def power(t,g,d=2.0):g=g*.68;put(t,boom(d,150,18),g);put(t,bp(nz(d*.5),120,2600)*env(T(d*.5),.002,d*.09),g*.35);put(t,iron(73.4,d),g*.14)
# ---- we are losing
horn(.02,1.7,73.4,.18);drum(.03,.34);[march(.4+i*.31,.085) for i in range(5)]
put(2.0,boom(1.0,90,26),.34);rubble(2.05,.09,10,.6);put(2.0,fire(4.2,200,1800),.06);put(2.9,boom(1.1,80,24),.36);put(3.0,growl(.7,30,2),.07)
put(3.95,bp(nz(.9),250,800)*hold(T(.9),.3,.4),.045);put(4.0,chime(294,1.3),.04);[step(4.62+i*.12,.05,.3) for i in range(3)];put(4.75,chime(440,1.2),.035);put(5.45,whoosh(.25,300,2200,.6),.05);put(5.76,iron(tune(587),1.1),.085);tick(5.76,.05,700)
# ---- you came back
put(6.34,whoosh(.35,300,4000,.8),.10)
for i in range(5):thud(6.62+.07*i,.13,1.1,(i-2)*.35);put(6.64+.07*i,chime((587,698,880,1047,1175)[i],.6),.035,(i-2)*.3)
put(6.9,crowd(.5,.95,5),.05);horn(6.6,.8,147,.06)
press(8.38,(587,880));[thud(8.80+i*.042,.07,1.3,rs.rand()*1.4-.7) for i in range(13)];put(9.26,boom(.6,120,40),.18);put(9.26,chime(1047,1.0),.05);put(9.55,bp(nz(.35),150,700)*hold(T(.35),.05,.1),.05)
for i in range(18):zip_(9.9+i*.014,.04,rs.rand()*1.6-.8,.35)
for i in range(6):twang(9.89+i*.03,.06,rs.rand()-.5)
press(11.26,(784,1175))
for i in range(22):a=11.9+i*.032;put(a,boom(.3,110,42),.15*(.6+.4*rs.rand()),rs.rand()*1.6-.8);clash(a+.02,.022,rs.rand()*1.6-.8)
put(11.85,fire(1.2,300,3500),.05);put(12.22,boom(.7,120,36),.24);put(12.22,chime(880,1.0),.05);put(12.24,iron(147,1.2),.08);[clash(12.85+i*.015,.035,rs.rand()*1.4-.7) for i in range(8)];put(12.95,boom(.7,110,36),.24)
press(14.06,(880,1175));swirl(14.6,.45,.07);[put(14.75+i*.05,chime(f,1.0),.04,(i%3-1)*.5) for i,f in enumerate((587,698,880,1047,1175,1397,1760))];put(15.1,chime(1175,1.0),.05);put(15.1,boom(.5,120,40),.14);magic(15.9,.8,.09,(147,294,440,587));put(15.9,bell(tune(1760),1.2),.045)
press(17.34,(698,1047));put(17.45,lp(nz(1.4),190)*hold(T(1.4),.15,.4),.36);rubble(17.75,.10,14,.8);put(18.15,boom(1.5,90,22),.52);put(18.28,chime(1175,1.0),.05);put(18.75,growl(.5,44,4),.14);put(19.0,boom(1.0,80,24),.34)
# ---- both sides
horn(19.52,1.3,147,.12);horn(19.57,1.2,220,.06);[drum(19.55+i*.42,.28,1.1) for i in range(3)];put(19.6,crowd(1.2,.75,4),.13);[clash(19.65+i*.14,.03,rs.rand()*1.4-.7) for i in range(8)]
horn(20.74,1.2,73.4,.20);[drum(20.8+i*.42,.36,.9) for i in range(3)];[march(20.8+i*.2,.11) for i in range(5)];put(21.1,growl(.8,36,3),.14)
# ---- everything we had
horn(21.88,.8,147,.07);put(21.88,crowd(1.3,.8,5),.13);[march(21.9+i*.1,.08) for i in range(12)]
for i in range(20):zip_(21.9+i*.05,.04,rs.rand()*1.8-.9,.35)
for a in(22.3,22.7,23.0):put(a,boom(1.1,120,28),.46);[clash(a+i*.02,.05,rs.rand()*1.4-.7) for i in range(6)]
magic(22.45,.6,.07,(294,440,587))
put(23.2,growl(.5,40,3),.14);put(23.25,whoosh(.5,60,700,.6),.12);put(23.62,whoosh(.52,80,2200,.85),.26);put(23.75,fire(.9,110,3000),.20);power(24.06,.74,1.8);[clash(24.08+i*.02,.06,rs.rand()*1.6-.8) for i in range(10)]
for i in range(5):put(24.86+i*.27,whoosh(.4,120,1500,.5),.11,(i-2)*.35);put(24.95+i*.28,boom(.5,110,36),.24,(i-2)*.35);clash(25.0+i*.26,.03,(i-2)*.3)
put(25.0,crowd(1.0,1.2,5),.06)
put(26.88,boom(1.6,90,20),.68);rubble(26.92,.10,9,.6);put(26.45,growl(.8,32,3),.10)
put(27.3,whoosh(.8,60,800,.6),.16);put(27.35,fire(1.0,110,2600),.16);put(27.85,roar(.6,46,.9),.15);heart(28.35,.22);heart(28.85,.24)
# ---- dark
put(29.34,whoosh(.85,60,900,.9),.16);put(29.4,chord(.8,(55,58.3,110))*(T(.8)/.8),.14);put(30.16,boom(1.6,70,18),.50)
x=T(.5);put(30.72,bp(nz(.5),200,3600)*env(x,.01,.14)+lp(nz(.5),300)*env(x,.01,.1),.15);put(30.98,hp(nz(1.1),2500)*env(T(1.1),.01,.25),.05)
[tick(31.5+i*.035+rs.rand()*.02,.016+.016*min(1,i/40),900+rs.rand()*1500,rs.rand()*1.6-.8) for i in range(104)];[clash(32.1+i*.11+rs.rand()*.05,.010+.006*min(1,i/8),rs.rand()*1.6-.8) for i in range(28)]
for i,a in enumerate((32.95,33.75,34.45,35.1)):heart(a,.18+.03*i)
put(33.75,bp(nz(1.2),300,1100)*(.5+.5*np.sin(T(1.2)*23))*hold(T(1.2),.2,.4),.035)
put(35.05,lp(nz(1.9),130)*hold(T(1.9),.5,.6),.20);put(35.93,boom(1.3,90,24),.34);put(35.93,bell(tune(147),2.0),.08);put(35.93,chord(1.2,(73.4,110,155.6))*hold(T(1.2),.02,.8),.07)
put(37.02,whoosh(.48,60,700,.9),.10);power(37.52,.66,2.0);crack(37.6,.10);crack(37.78,.09,.3);crack(37.95,.07,-.3);aura(37.55,1.4,.12)
# ---- the god of darkness
aura(38.85,5.5,.16)
for a in(39.32,39.88):put(a,boom(1.1,85,24),.42);put(a,iron(98,.7),.05);crack(a+.03,.04)
put(40.56,iron(110,1.1),.10);put(40.52,whoosh(.4,120,1600,.6),.08);clash(40.7,.04,.3)
put(41.58,whoosh(.2,500,4200,.8),.07);put(41.62,bell(tune(880),1.6),.07);put(41.62,boom(.8,110,34),.26)
[crack(43.25+i*.09,.06+.01*i,(i%3-1)*.5) for i in range(7)];put(43.82,boom(1.4,100,22),.48);rubble(43.85,.09,10,.6);put(43.1,lp(nz(1.2),150)*(T(1.2)/1.2)*hold(T(1.2),.05,.25),.28)
aura(44.3,3.4,.13);put(44.7,whoosh(.3,150,2400,.9),.13);power(45.0,.62,2.0);put(45.0,chord(2.4,(73.4,110,146.8,220))*hold(T(2.4),.02,1.2),.13);horn(45.0,1.7,73.4,.12);put(45.02,iron(tune(587),1.3),.06)
put(46.4,boom(.9,120,32),.34);put(46.4,chime(587,1.3),.055);put(46.41,chime(880,1.3),.04)
put(47.8,growl(.6,44,9),.10);put(48.2,whoosh(.5,60,600,.6),.08);put(48.86,boom(1.5,90,20),.60);rubble(48.9,.09,9,.6);[clash(48.0+i*.07,.018,rs.rand()*1.6-.8) for i in range(14)]
# ---- one swing
put(49.95,whoosh(.8,80,1600,.85),.14);aura(49.6,1.5,.20);put(50.1,chord(.9,(73.4,110,146.8,220,293.7))*(T(.9)/.9)**2,.13);power(50.62,.52,1.0)
put(51.06,whoosh(.34,200,5000,.85),.26);power(51.34,.80,1.5);put(51.34,hp(nz(.5),2600)*env(T(.5),.001,.07),.16);put(51.40,whoosh(1.0,120,2600,.92),.24)
power(52.42,.92,2.0);rubble(52.45,.20,20,.9);crack(52.43,.18);put(52.43,iron(311,1.4),.10);[put(52.75+i*.16,bell(620+i*90,.25),.035*(1-.1*i),.4) for i in range(5)]
put(53.45,whoosh(1.52,90,2600,.96),.24);put(54.98,boom(3.0,150,16),.58);crack(54.98,.20);crack(55.1,.16,.3);put(54.98,bp(nz(1.6),100,2400)*env(T(1.6),.002,.30),.18);put(55.3,lp(nz(2.6),170)*hold(T(2.6),.3,1.2)*(.7+.3*np.sin(T(2.6)*39)),.19);rubble(55.1,.16,26,2.0);put(55.62,boom(2.0,100,18),.24)
put(57.45,whoosh(1.1,50,600,.9),.20);put(57.5,bp(nz(1.0),90,420)*(T(1.0))**1.5,.12);power(58.56,.86,2.2);rubble(58.6,.16,18,1.0)
[march(59.2+i*.09,.085) for i in range(16)];put(59.22,crowd(1.5,.62,7),.12);[clash(59.6+i*.1,.022,rs.rand()*1.6-.8) for i in range(12)]
put(61.22,whoosh(.2,300,1800,.6),.03);pop(61.24,.05,1.2);put(61.78,chime(587,.8),.045);put(61.9,chime(880,.9),.045)
# ---- we won
put(62.46,whoosh(.25,300,3200,.9),.09);put(62.72,boom(1.0,120,34),.36);put(62.72,chord(1.4,(147,294,440,587))*hold(T(1.4),.01,.8),.12);[put(62.74+i*.06,chime(f,1.1),.045,(i%3-1)*.5) for i,f in enumerate((587,698,880,1047,1175,1397))];put(62.6,crowd(2.0,.95,5),.14);horn(62.72,1.2,147,.09)
for i in range(7):pop(62.75+i*.19,.07,1+rs.rand()*.5,rs.rand()*1.4-.7);tick(62.77+i*.19,.03,2600,rs.rand()*1.4-.7)
put(64.5,crowd(1.2,.9,5),.06);aura(64.2,2.4,.10);put(65.8,bp(nz(.9),200,800)*hold(T(.9),.3,.4),.06);put(66.25,bell(tune(147),1.5),.06)
put(67.34,boom(1.4,70,20),.40);put(67.34,chord(.9,(73.4,77.8,110))*hold(T(.9),.01,.6),.09);heart(67.75,.18)
# ---- the galaxy
def space(t,d,g,up=1):x=T(d);put(t,sum(np.sin(2*np.pi*np.cumsum(f*(1+.02*up*x/d+.003*np.sin(x*5+i)))/SR)*(.6+.4*np.sin(x*(3+i)+i)) for i,f in enumerate((73.4,110,146.8,293.7,440,659)))*hold(x,d*.25,d*.35),g)
space(68.15,2.0,.12);put(68.3,whoosh(1.0,50,900,.8),.20);put(68.8,boom(1.8,70,18),.52);[put(69.1+i*.08,chime(f,1.2),.03,(i%3-1)*.6) for i,f in enumerate((1175,1397,1760,2093,1760,1397))]
x=T(.95);put(70.0,(bp(nz(.95),200,4200)*(.35+.65*(np.sin(2*np.pi*(26+20*x)*x)>0))+lp(nz(.95),300))*np.minimum(1,x/.05)*np.exp(-np.maximum(0,x-.7)*9),.34);put(70.02,boom(1.4,110,22),.50);power(70.74,.78,2.4);space(70.8,2.3,.14,-1)
put(71.25,growl(1.0,28,2),.16);put(71.80,boom(1.6,80,20),.52);put(71.80,bell(tune(220),2.0),.09);put(72.14,boom(1.2,100,26),.44);put(72.14,chord(.7,(73.4,103.8,155.6))*hold(T(.7),.01,.4),.10)
for K,k in((73.10,(587,784)),(73.56,(784,1175)),(74.12,(587,880))):press(K,k)
put(74.56,whoosh(.32,200,3200,.9),.14);put(74.86,boom(1.3,130,28),.50);put(74.86,fire(.45,200,3200),.12);put(74.86,chord(.9,(147,220,294,440))*hold(T(.9),.01,.6),.09)
space(75.65,1.4,.13,-1);put(75.7,growl(1.2,26,2),.16);put(76.16,boom(1.8,80,18),.58)
# ---- he is ready
aura(77.05,2.3,.18);put(77.45,whoosh(.55,80,2000,.85),.14);power(78.0,.62,1.8);put(78.0,chord(1.3,(73.4,110,146.8,220,293.7))*hold(T(1.3),.02,.8),.12);horn(78.05,1.1,73.4,.10);put(78.38,iron(tune(880),1.2),.05)
space(79.3,2.2,.15);put(79.35,whoosh(2.15,50,2200,.97),.32);put(79.4,roar(2.0,34,.8),.18);[drum(79.5+i*.3,.22+.05*i,.9) for i in range(7)];put(81.5,boom(1.6,100,18),.55)
# ---- wait for part four
put(82.1,whoosh(.3,200,3000,.9),.06);put(81.98,boom(.9,120,32),.20);put(82.06,chime(587,1.1),.045)
for i in range(3):pop(82.28+i*.12,.06,.9+.1*i);put(82.3+i*.12,chime((587,880,1175)[i],.6),.035)
for i in range(10):a=81.56+.7+.38+i*.72;tick(a,.055,900);pop(a+.01,.05,1);put(a+.02,chime((784,1175,880)[i%3],.5),.035)
for i in range(18):march(82.5+i*.4,.03+.005*i)
for i in range(7):drum(86.9+i*.42,.14+.03*i,1)
horn(87.9,1.9,73.4,.15);put(89.45,whoosh(.5,200,3000,.92),.10)
L=L[:N]
# ---- the music (../level-zero/audio/music.mp3, not kept in the repo). it repeats itself every 51.1156 s, so the end is joined on from one round earlier. muffled while it is dark, gone for the ding
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','../level-zero/audio/music.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype(float)[int(.94*SR):]
a,k,q=int(70*SR),int(.25*SR),int(51.1156*SR);w=np.linspace(0,1,k)[:,None];M=np.concatenate([m[:a],m[a:a+k]*np.cos(w*np.pi/2)**2+m[a-q:a-q+k]*np.sin(w*np.pi/2)**2,m[a-q+k:]])[:N];assert len(M)==N,len(M)
t=T(D);dark=np.interp(t,[0,6.2,6.6,20.6,20.8,21.8,22,23.9,24.1,28.2,29.3,30.1,38.8,40.4,44.9,45.05,47.7,48,50.9,51.0,55,55.1,57.3,60.9,62.3,62.5,64.1,66.6,68.1,69.9,70.0,72.8,73,75.6,76,77.9,78,81.4,81.9,82.6,90],[.7,.7,0,0,.8,.8,0,0,.7,.8,1,1,1,.6,.5,0,0,.4,.4,.2,.2,0,.3,.7,.1,0,0,.9,1,.9,.2,.5,.2,.2,.7,.5,0,.5,.9,0,0]);M=M*(1-dark[:,None])+np.stack([lp(M[:,i],700) for i in(0,1)],1)*dark[:,None]*1.2
M*=np.interp(t,[0,6.2,6.6,21.8,24.0,24.2,26.4,28.2,29.4,30.2,31.0,31.3,33.6,36.9,38.8,40.4,44.9,45.05,47.7,50.6,50.95,51.3,52.3,52.45,53.3,54.9,55.05,57.3,59.4,60.8,62.3,62.5,64.1,66.9,68.1,70,72.8,73,75.6,77.9,78.1,81.3,81.5,82.2,82.6,D],[.8,.8,1.1,1.1,1.1,.5,.8,.5,.4,.12,.05,.12,.12,.10,.35,.6,.7,1.15,1.1,.9,.15,.5,.6,.25,.3,.35,.9,.8,.5,.4,.7,1.3,1.1,.35,.5,1.1,.9,.9,.8,.9,1.2,1,0,.1,1.15,1.1])[:,None];L+=M/np.sqrt((m**2).mean())*MUSIC
# the voice: one level for all four takes, nothing else is done to it
V=np.zeros(N);n=min(N,len(v));V[:n]=v[:n];V*=10**(2.0/20)
e=lp(np.abs(V),6);e=np.clip(e/(.22*e.max()),0,1);L*=(1-.45*e)[:,None]*.55
f=np.ones(N);k=int(.10*SR);f[-k:]=np.linspace(1,0,k)
# a soft ceiling on everything but the voice, so the voice itself is never turned down
from scipy.ndimage import minimum_filter1d,uniform_filter1d
C=.70;room=np.maximum(C-np.abs(V),.04);g=np.minimum(1,room/np.maximum(np.abs(L).max(1),1e-9));g=uniform_filter1d(minimum_filter1d(g,int(.012*SR)),int(.010*SR));L*=g[:,None];X=(L+V[:,None])*f[:,None]
print('lowest gain of the rest',g.min().round(2),'peak',np.abs(X).max().round(3),'voice peak',np.abs(V).max().round(3))
print('squeezed most at',[(round(i/10,1),g[int(i*SR/10):int((i+1)*SR/10)].min().round(2)) for i in range(900) if g[int(i*SR/10):int((i+1)*SR/10)].min()<.7])
sf.write('audio/mix.wav',X,SR,subtype='PCM_16');sf.write('audio/voice_level.wav',V,SR,subtype='PCM_16');sf.write('audio/rest.wav',L,SR,subtype='PCM_16')
