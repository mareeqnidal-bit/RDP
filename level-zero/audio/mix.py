# makes every sound from noise and tones, places each on the second it is seen, and mixes it under the voice
import numpy as np,soundfile as sf,subprocess,io
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;D=92.4;MUSIC=.085;N=int(D*SR);L=np.zeros((N+SR*5,2));rs=np.random.RandomState(4)
v,sr=sf.read('audio/voice.wav');v=v if v.ndim==1 else v.mean(1);g=np.gcd(SR,sr);v=resample_poly(v,SR//g,sr//g)
def T(d):return np.arange(int(d*SR))/SR
def nz(d):return rs.randn(int(d*SR))
r2=np.random.RandomState(9)
def bed():return np.concatenate([nz(90.0),r2.randn(N-int(90*SR))])# noise as long as the film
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
# ---- the place: small waves under the boards, gulls by day, rain, the deep hum of the night
t=T(D);w=bp(bed(),200,900);w/=np.abs(w).max();lap=np.clip(np.sin(t*1.15)+.5*np.sin(t*1.9+1),0,2)**1.5
lv=np.interp(t,[0,34.2,35,37,38.4,39.2,40.6,41,46,60,65.1,65.3,66.65,66.8,69,71,79,80,90],[1,1,.6,.6,.9,.12,.15,1.5,1.3,1.1,.8,.12,.10,1.2,.7,.5,.5,1,1]);w*=.055*(.45+.4*lap)*lv
r=lp(bed(),110);r/=np.abs(r).max();m=np.interp(t,[0,40.2,41.2,43,48,60,65.1,65.3,66.6,66.7,69,71,72],[0,0,1,.55,.6,.55,.6,.06,.12,1,.4,.12,0])
rn=hp(bed(),1200);rn/=np.abs(rn).max();rn*=.13*np.interp(t,[0,34.2,34.45,36.9,37.25,41.2,42,45,47,48,62.3,62.5,63.4,63.6],[0,0,1,1,0,0,.35,.35,.25,0,0,.3,.3,0],right=0)
L[:N,0]+=w+r*.26*m+rn;L[:N,1]+=np.roll(w,5000)+r*.26*m+np.roll(rn,7000)
def gull(t0,g,p):
    for i,(d,f) in enumerate(((.28,1500),(.2,1650),(.2,1600),(.2,1500))):x=T(d);put(t0+i*.27,(lambda ph:bp((ph%1)*2-1,1200,3600))(np.cumsum(f*(1+.18*np.sin(np.pi*x/d)))/SR)*hold(x,.03,.08),g,p)
gull(.5,.030,-.6);gull(21.7,.028,.6);gull(27.4,.022,-.5);gull(80.3,.030,.5)
# ---- in this town
put(0,whoosh(.5,300,1600,.2),.07);put(.1,crowd(1.6,1.1,4),.035)
for i,(a,f) in enumerate(((.35,784),(.55,988),(.8,1175),(2.0,1047),(2.35,1319))):put(a,chime(f,.8),.045,(-.5,.4,0,-.4,.5)[i])
creak(3.5,.5,85,.05);put(3.55,whoosh(.45,200,1200,.7),.13);put(3.98,chime(880,.7),.05);splash(3.9,.5,.05)
for i in range(4):put(5.0+i*.13,bp(nz(.08),250,1200)*env(T(.08),.01,.02),.05)
put(5.55,chime(1175,.8),.05);put(6.5,whoosh(.35,300,1800,.7),.11);pop(6.86,.13,.6);put(6.9,bp(nz(.2),500,2400)*env(T(.2),.004,.04),.09);put(7.25,chime(1319,.8),.05)
put(8.45,whoosh(.45,250,1500,.6),.12);put(9.45,whoosh(.3,200,1200,.7),.12);put(9.76,boom(.8,130,38),.42);wood(9.77,.13);[put(9.78+i*.04,chime(f,1.0),.05,(i-1)/2) for i,f in enumerate((392,494,587))]
put(10.4,whoosh(.25,400,2000),.06);put(11.72,whoosh(.2,400,2400),.08);pop(11.85,.06,.8)
# ---- a zero
put(12.55,whoosh(.4,300,900),.04);slide(13.42,.5,620,240,.06);pop(13.72,.10,.5);put(13.75,chime(277,1.2),.04)
for i in range(7):tick(14.3+i*.075,.06,2600,(i%2)*.6-.3)
put(15.68,chime(1568,.7),.05)
for i in range(3):tick(15.75+i*.1,.05,3000)
put(16.18,hp(nz(.05),1500)*env(T(.05),.001,.012),.26);put(16.2,chime(1200,.25),.08)
x=T(.42);ph=np.cumsum(520+420*np.minimum(1,x/.09)-260*x/.42)/SR;put(16.24,(bp((ph%1)*2-1,700,1300)+bp((ph%1)*2-1,2200,3100)*.4)*hold(x,.012,.12),.11)
put(17.0,crowd(1.8,1.2,8),.11);put(17.3,crowd(1.4,1.4,10),.06,.4)
# ---- lunch
def bite(t0,g=.17):put(t0,bp(nz(.12),700,4500)*env(T(.12),.002,.028),g);[put(t0+.17+i*.13,bp(nz(.06),350,1700)*env(T(.06),.008,.018),g*.5) for i in range(2)]
bite(19.24);put(20.14,whoosh(.12,500,2500),.08);bite(20.24,.15);put(20.53,whoosh(.12,500,2500),.08);bite(20.6,.15);put(20.96,whoosh(.12,500,2500),.08);bite(21.02,.15);put(21.2,chime(247,.9),.03)
# ---- making it go up
pop(21.6,.06,.6);creak(22.0,.35,140,.03);
for i in range(4):pop(22.45+i*.22,.05,1.3)
put(23.42,whoosh(.18,300,1500),.1);boom_=boom(.35,130,50);put(23.56,boom_,.22);wood(23.56,.16);[wood(23.68+i*.13,.07-i*.02,.3) for i in range(2)]
x=T(.5);put(24.3,bp(nz(.5),300,1400)*hold(x,.2,.2),.05);creak(24.75,.45,95,.04)
creak(25.35,.62,70,.13);[tick(25.45+i*.09,.05+i*.01,500) for i in range(6)]
put(26.0,boom(1.0,150,34),.5);wood(26.0,.32);wood(26.05,.2,-.5);wood(26.1,.2,.5);splash(26.22,1.0,.26);[wood(26.4+i*.13,.08,rs.rand()-.5) for i in range(3)]
for i in range(9):put(27.12+i*.15,iron(620+rs.rand()*160,.16)+hp(nz(.16),2000)*env(T(.16),.002,.02),.055,rs.rand()*.6-.3)
creak(27.1,1.3,60,.06);splash(27.45,1.1,.12);put(28.45,iron(190,.8),.10)
creak(28.9,1.38,75,.10);slide(29.4,.88,300,620,.03)
put(30.28,hp(nz(.1),900)*env(T(.1),.001,.02),.36);put(30.28,iron(910,.9),.17);put(30.3,whoosh(.4,300,2200,.3),.14);[put(30.4+i*.06,iron(1300+rs.rand()*900,.25),.04,rs.rand()-.5) for i in range(5)]
splash(30.8,1.0,.30);put(30.8,boom(.7,90,32),.3);wood(30.84,.12,.4)
for i in range(4):put(31.32+i*.24,bp(nz(.2),900,4200)*hold(T(.2),.06,.09),.07,(i%2)*.4-.2)
put(32.42,whoosh(.25,400,2200),.08);pop(32.6,.08,.7);[put(33.75+i*.06,chime(f,1.0),.055,(i-1)/2) for i,f in enumerate((587,698,880))]
put(34.32,boom(1.6,70,26),.28);put(34.32,bp(nz(1.4),90,600)*env(T(1.4),.05,.4),.16);slide(34.62,.8,560,200,.045)
put(35.5,crowd(1.7,1.15,9.5),.15);put(35.7,crowd(1.45,1.38,11),.08,.5);put(35.6,crowd(1.5,1.0,8.5),.07,-.5)
# ---- the night
put(37.2,chime(330,2.0),.045);put(38.2,chime(247,2.2),.045);[put(39.2+i*.42,chime(1900+i*120,.12),.012,.5) for i in range(2)]
put(40.2,boom(1.4,46,26),.32);put(40.95,boom(2.4,70,22),.62);splash(40.95,2.0,.34);splash(41.3,1.6,.16,-.6);put(41.1,growl(1.1,46,3),.16)
put(41.38,iron(220,1.5),.09);put(41.38,whoosh(.4,900,4000,.3),.07);creak(42.7,1.0,38,.12);put(42.35,boom(.9,60,26),.30);put(42.9,whoosh(1.2,60,500,.5),.16);put(42.5,whoosh(1.4,200,900,.5),.05,-.5)
put(44.95,whoosh(1.2,100,1200,.75),.14)
for a,f,g in((46.22,392,.36),(46.6,466,.40),(47.1,587,.58)):put(a,boom(.9,120,36),g);put(a,iron(f/2,1.3),.12);put(a,bp(nz(.3),300,3000)*env(T(.3),.002,.05),.10)
put(47.15,growl(.8,52,6),.13)
for i in range(11):step(48.02+i*.186,.12,rs.rand()*.4-.2)
x=T(1.4);ph=np.cumsum(300+60*np.sin(x*5)+60*x)/SR;put(48.35,(bp((ph%1)*2-1,700,1200)+bp((ph%1)*2-1,2200,3000)*.3)*hold(x,.1,.2),.055)
put(50.12,whoosh(.6,60,600,.7),.22);[step(50.08+i*.17,.1) for i in range(3)];creak(50.5,.4,55,.10)
put(50.94,boom(.8,190,44),.62);put(50.94,hp(nz(.12),700)*env(T(.12),.001,.025),.30);put(50.98,whoosh(.55,400,3800,.2),.22);slide(51.5,1.1,1500,520,.05)
put(52.2,whoosh(.5,400,2400,.5),.08);put(52.66,bp(nz(.3),300,1800)*env(T(.3),.004,.06),.13);splash(52.8,.4,.08,.5)
put(52.92,crowd(1.7,1.4,4.5),.13)
for i in range(22):step(52.95+i*.075,.08,rs.rand()*1.6-.8)
for a in(53.3,54.0):put(a,boom(1.1,60,25),.40)
# ---- the kid
put(54.65,chime(523,1.8),.05);put(55.3,chime(440,1.8),.045);x=T(.45)
for i,a in enumerate((55.72,56.45)):ph=np.cumsum((430-i*20)*(1+.18*np.sin(np.pi*x/.45))*(1+.02*np.sin(x*44)))/SR;put(a,(bp((ph%1)*2-1,700,1250)+bp((ph%1)*2-1,2300,3100)*.35)*hold(x,.05,.12),.05)
put(56.1,boom(.9,58,25),.32);put(56.9,growl(.6,48,4),.08)
for i in range(8):step(57.32+i*.19,.13,-.5+i*.07)
put(58.86,bp(nz(.4),400,3000)*hold(T(.4),.03,.25),.13);wood(59.05,.12);put(59.05,boom(.6,110,40),.28);put(59.4,whoosh(.8,200,900),.05)
creak(60.4,1.0,34,.12);put(60.95,boom(.4,60,30),.18);put(61.45,chime(330,.9),.05);tick(61.2,.05,700)
for i in range(5):put(62.45+i*.21,growl(.17,62-i*2,2),.24+.02*(i%2))
for a in(62.7,63.1):put(a,boom(.5,70,30),.24)
creak(63.55,.7,36,.13);put(63.55,whoosh(.8,60,500,.6),.18);put(64.36,whoosh(.95,80,1500,.8),.42);put(64.5,growl(.65,58,8),.20)
# quiet, slow, a heart
for a in(65.3,65.85,66.32):heart(a,.30)
x=T(1.35);put(65.36,chord(1.35,(147,220,294))*(x/1.35)**2,.07)
# the hit
put(66.72,boom(2.2,200,26),.95);put(66.72,bp(nz(1.6),120,4000)*env(T(1.6),.002,.16),.40);put(66.72,iron(260,2.2),.18);put(66.75,whoosh(.9,300,5000,.12),.25)
for k in range(16):put(67.08+k*.066+rs.rand()*.02,bp(nz(.08),400,3400)*env(T(.08),.002,.02),.05+k*.012,rs.rand()-.5)
put(68.18,boom(1.8,110,28),.70);put(68.18,bp(nz(1.4),150,3500)*env(T(1.4),.003,.22),.42)
for k in range(20):put(68.3+k*.05+rs.rand()*.05,bp(nz(.12),250,1800)*env(T(.12),.002,.03),.11*(1-k/26),rs.rand()*1.4-.7)
put(68.62,growl(.75,74,9),.20);[splash(68.75+i*.17,.5,.10,rs.rand()-.5) for i in range(4)]
tick(69.7,.10,900);tick(69.95,.05,1100);[put(70.05+i*.16,bp(nz(.1),1200,5000)*hold(T(.1),.03,.05),.055) for i in range(4)];put(69.45,chime(659,.7),.03)
# ---- the counter
put(70.95,whoosh(.25,400,2600,.6),.10);put(71.18,iron(520,.6),.07)
q=71.12
while q<72.6:tick(q,.055,2300);q+=.045+.05*((q-71.1)/1.5)**2
for a in(72.75,72.98,73.2):tick(a,.08,2100)
tick(73.48,.14,1700);put(73.5,iron(440,.9),.10);put(73.5,boom(.4,110,45),.2)
creak(74.9,.45,120,.06);[tick(74.92+i*.05,.04,1500) for i in range(9)]
for i in range(9):tick(75.36+i*.05,.09,1900+i*70)
put(75.8,boom(.7,120,40),.36);[put(75.8+i*.03,chime(f,1.4),.08,(i-1)/2) for i,f in enumerate((440,587,698))]
put(77.0,chime(392,1.6),.05);x=T(2.0);put(77.0,chord(2.0,(233,294,349,466))*(x/2)**2,.13)
put(78.62,whoosh(.42,300,3000,.8),.14);creak(78.62,.36,130,.05)
put(79.03,boom(1.8,170,30),.75);put(79.03,iron(330,1.6),.12);[put(79.04+i*.035,chime(f,2.0),.085,(i-2)/3) for i,f in enumerate((466,587,698,932,1175))]
put(79.05,chord(1.0,(117,233,349,466,587))*hold(T(1.0),.04,.3),.12);put(79.15,crowd(.95,1.25,5),.12)
for k in range(12):put(79.3+k*.06,chime([1047,1319,1568,1976][rs.randint(4)],.7),.025,rs.rand()*1.6-.8)
# ---- morning
for i in range(4):step(80.1+i*.24,.12,-.3)
put(80.9,iron(1400,.4),.05);put(81.15,chime(784,.7),.05);put(81.2,growl(.7,70,4),.05);put(81.5,chime(988,.7),.05)
for i in range(3):step(82.28+i*.22,.10)
put(82.55,whoosh(.5,150,1600,.85),.20);put(83.02,iron(300,1.8),.34);put(83.02,boom(.7,160,45),.42);put(83.05,hp(nz(.15),1500)*env(T(.15),.001,.03),.14);put(83.2,whoosh(.4,300,2000,.3),.08);put(83.55,iron(210,.5),.05,.8)
for i in range(8):tick(83.72+i*.085,.07,2600,.5-(i%2)*.3)
put(84.55,hp(nz(.05),1500)*env(T(.05),.001,.012),.28);x=T(.6);ph=np.cumsum(560+460*np.minimum(1,x/.1)-300*x/.6)/SR;put(84.6,(bp((ph%1)*2-1,700,1300)+bp((ph%1)*2-1,2200,3100)*.4)*hold(x,.012,.15),.12)
put(85.7,chime(440,.8),.04);tick(86.18,.05,1500);tick(86.28,.05,1500)
for i in range(3):tick(86.95+i*.11,.06,2700)
put(87.35,whoosh(.4,120,1000,.7),.20);creak(87.3,.45,60,.09);put(87.75,iron(230,.9),.13);put(87.75,boom(.4,90,40),.2)
put(88.17,chime(1568,.6),.06);[tick(88.42+i*.045,.05,1800+i*90) for i in range(7)]
put(88.75,boom(.9,150,36),.50);[put(88.75+i*.03,chime(f,1.2),.09,(i-1.5)/3) for i,f in enumerate((587,698,932,1175))];x=T(.35);put(89.3,(bp((np.cumsum(620+380*x/.35)/SR%1)*2-1,700,1500))*hold(x,.02,.1),.05)
# ---- like and subscribe
put(89.98,whoosh(.22,400,2600,.6),.10);pop(90.16,.13,.8);[put(90.17+i*.04,chime(f,.9),.075,(i-.5)*.6) for i,f in enumerate((784,1175))]
put(90.86,whoosh(.26,250,1900,.7),.14);pop(91.10,.14,.6);put(91.10,boom(.6,130,40),.30);[put(91.11+i*.045,chime(f,1.2),.085,(i-1)/2) for i,f in enumerate((587,880,1175))]
put(91.15,crowd(1.1,1.25,5),.09);put(91.62,chime(2093,.7),.06,.3);put(91.72,chime(2093,.6),.045,.3)
L=L[:N]
# ---- the music (audio/music.mp3, not kept in the repo): it repeats itself every 51.1156 s, so the end is joined on from one round earlier. it holds its breath when the sea goes quiet and before the hit
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','audio/music.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,'<f4').reshape(-1,2).astype(float)[int(.94*SR):]
a,k,q=int(70*SR),int(.25*SR),int(51.1156*SR);w=np.linspace(0,1,k)[:,None];M=np.concatenate([m[:a],m[a:a+k]*np.cos(w*np.pi/2)**2+m[a-q:a-q+k]*np.sin(w*np.pi/2)**2,m[a-q+k:]])[:N]
t=T(D);dark=np.interp(t,[0,38,39.2,41.4,69.2,71],[0,0,1,1,1,0]);M=M*(1-dark[:,None])+np.stack([lp(M[:,i],700) for i in(0,1)],1)*dark[:,None]*1.25
M*=np.interp(t,[0,38.3,39.3,40.9,41.5,64.9,65.2,69.0,69.6,88.7,D],[1,1,0,0,.95,.95,0,0,1,1,1])[:,None]
L+=M/np.sqrt((m[:a]**2).mean())*MUSIC
# the voice always wins
V=np.zeros(N);n=min(N,len(v));V[:n]=v[:n];V/=np.abs(V).max();e=lp(np.abs(V),6);e=np.clip(e/(.22*e.max()),0,1);L*=(1-.42*e)[:,None]
X=L*.95+V[:,None]*.80;f=np.ones(N);k=int(.12*SR);f[-k:]=np.linspace(1,0,k);X=np.tanh(X*f[:,None]*1.05)
sf.write('audio/mix.wav',X/np.abs(X).max()*.72,SR,subtype='PCM_16')
