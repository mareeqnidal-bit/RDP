import json,sys,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
from scipy.signal import resample_poly
W,P=sys.argv[1],sys.argv[2]
k=Kokoro(W+'/kokoro-v1.0.onnx',W+'/voices-v1.0.bin')
# text, gap after, speed
L=[("In this town, when you turn thirteen, you get a power.",.28,1.06),
("There are six.",.2,1.05),
("Fire.",.24,1.0),("Ice.",.24,1.0),("Lightning.",.22,1.0),("Flying.",.24,1.0),("Strength.",.24,1.0),("And, plants.",.42,1.0),
("You touch the stones, and one of them lights up.",.45,1.06),
("I turned thirteen.",.3,1.0),("I touched every single one.",.35,1.0),("And I got nothing.",.75,.9),
("So everybody called me, No Power Guy.",.35,1.05),
("They even wrote it on my cake.",.75,1.05),
("I tried to get one anyway.",.4,1.04),
("I ate a whole bag of chili peppers, to get fire.",.3,1.08),("I got hiccups.",.75,.95),
("I jumped off the salt pile, to fly.",.45,1.08),("I did not fly.",.7,.92),
("I pushed the heavy cart, for strength.",.3,1.08),("It rolled back over my foot.",.7,1.0),
("And every time, they laughed a little louder.",.55,1.0),
("So I stopped trying.",.5,.92),("I just sat by the stone in the middle.",.3,.98),("The blank one.",.4,.92),
("Nobody ever asked why it was blank.",.95,.95),
("Then one day, the sky went dark.",.45,.95),("A meteor was coming.",.4,.95),("It was as big as the whole world.",.6,.93),
("Fire didn't stop it.",.2,1.08),("Ice didn't stop it.",.2,1.08),("Lightning just bounced off.",.35,1.05),
("The strongest kid in town sat down and cried.",.6,1.0),
("Everybody ran.",.45,.98),("But my hand felt warm.",.75,.9),
("So I walked out, all by myself.",.45,.95),("And I put my hand up.",2.2,.9),
("And it stopped.",2.7,.86),
("Nobody laughed.",.4,.92),("Nobody said anything.",.7,.92),
("Then, behind me, the blank stone lit up.",.8,.95),
("There were never six powers.",.35,1.0),("There were seven.",.75,.93),
("And mine was the strongest one.",.85,1.0),
("Now nobody calls me No Power Guy.",.55,1.02),
("It was still on my cake, though.",.45,1.02),("So I ate the, No.",1.9,1.0)]
sr=24000;out=[np.zeros(int(.12*sr))];t=.12;words=[];lines=[]
for txt,gap,sp in L:
    a,_=k.create(txt,voice='am_puck',speed=sp*.95,lang='en-us')
    a=np.asarray(a).squeeze()
    e=np.sqrt(np.convolve(a**2,np.ones(240)/240,'same'));ix=np.where(e>.012)[0]
    a=a[max(0,ix[0]-300):ix[-1]+900].copy()
    n=200;a[:n]*=np.linspace(0,1,n);a[-n:]*=np.linspace(1,0,n)
    a*=.13/np.sqrt((a**2).mean())
    a=resample_poly(a,100,111) # slightly younger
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
    out+=[a,np.zeros(int((gap*1.41 if gap<1.8 else gap)*sr))];t=sum(map(len,out))/sr
# the film is exactly 90 seconds
x=np.concatenate(out);print('voice',len(x)/sr);x=np.pad(x,(0,max(0,90*sr-len(x))))[:90*sr];t=90.0;out=[x]
sf.write(P+'/audio/voice-long.wav',np.concatenate(out),sr)
json.dump(dict(dur=round(t,3),lines=lines,words=words),open(P+'/audio/words-long.json','w'))
print(t);[print(x['s'],x['e'],x['t']) for x in lines]
