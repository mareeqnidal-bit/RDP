import json,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
W,P=sys.argv[1],sys.argv[2]
k=Kokoro(W+'/kokoro-v1.0.onnx',W+'/voices-v1.0.bin')
# text, gap after, speed
L=[("In this town, when you turn thirteen, you get a power.",.28,1.08),
("There are six.",.22,1.05),
("Fire!",.22,1.0),("Ice!",.22,1.0),("Lightning!",.2,1.0),("Flying!",.22,1.0),("Strength!",.22,1.0),("And, plants.",.4,1.0),
("I turned thirteen,",.25,1.0),("and I got nothing.",.75,.92),
("So everybody called me, No Power Guy.",.35,1.05),
("They even wrote it on my cake.",.6,1.05),
("Then a meteor came.",.45,.95),
("It was as big as the whole world.",.6,.95),
("Fire didn't stop it.",.2,1.08),("Ice didn't stop it.",.2,1.08),("Nobody could.",.7,.95),
("So I put my hand up.",2.3,.92),
("And it stopped.",2.6,.88),
("There were never six powers.",.3,1.0),("There were seven.",.75,.95),
("And mine was the strongest one.",.7,1.0),
("Oh, and they fixed my cake.",1.6,1.05)]
sr=24000;out=[np.zeros(int(.12*sr))];t=.12;words=[];lines=[]
for txt,gap,sp in L:
    a,_=k.create(txt,voice='am_puck',speed=sp,lang='en-us')
    a=np.asarray(a).squeeze()
    e=np.sqrt(np.convolve(a**2,np.ones(240)/240,'same'));ix=np.where(e>.012)[0]
    a=a[max(0,ix[0]-300):ix[-1]+900].copy()
    n=200;a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
    a*=.13/np.sqrt((a**2).mean())
    a=resample_poly(a,100,107) # slightly younger
    d=len(a)/sr
    ws=txt.split();wt=[]
    for w in ws:
        ph=len(k.tokenizer.phonemize(w.strip(',.!'),'en-us'))+.6
        if w[-1]==',':ph+=2.2
        wt.append(ph)
    s=sum(wt);c=t
    for w,x in zip(ws,wt):
        dd=(d-.03)*x/s;words.append(dict(w=w.strip(',.!'),s=round(c,3),e=round(c+dd,3),l=len(lines)));c+=dd
    lines.append(dict(t=txt,s=round(t,3),e=round(t+d,3)));
    out+=[a,np.zeros(int(gap*sr))];t=sum(map(len,out))/sr
sf.write(P+'/audio/voice.wav',np.concatenate(out),sr)
json.dump(dict(dur=round(t,3),lines=lines,words=words),open(P+'/audio/words.json','w'))
print(t);[print(x['s'],x['e'],x['t']) for x in lines]
