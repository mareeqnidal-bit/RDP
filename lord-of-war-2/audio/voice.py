# the narrator: the user's own four Fish Audio takes for part 2, each one whole and untouched. they only get a start time; the film follows them
# python voice.py WORKDIR(p1..p4.wav tokens.json) OUTDIR
import sys,json,numpy as np,soundfile as sf
W,OUT=sys.argv[1:3];SR=44100;D=90.0;AT=[.3,22.6,40.2,62.4]
X=["In this town the army came back|and this time they are way stronger|Black armor|Burning eyes|Swords bigger than my house|But you guys showed up|72 of you subscribed|so we got 72 soldiers|95 of you liked|so we got 95 archers|16 of you shared|so we got 16 titans|And 6 of you became|the Lord of War",
"But now there's two new powers|Every time you comment|you become a Dark Knight|And every time you favorite|you become a Magic Knight|I thought there was no way we could lose|Then the ground went quiet|And their king came back|with a new sword|and it was on fire",
"Our archers fired everything|The arrows just bounced off|Our soldiers charged|and got thrown over the town|One by one|the titans started falling|Then a Dark Knight jumped in front of me|and blocked the fire|A Magic Knight put a shield over the whole town|And for one second|I thought we were safe",
"Then the shield cracked|All six Lords of War|hit the king at the same time|and he didn't even move|He just laughed|Now the wall is gone|the titans are down|and it's just me|my little brother|and a frying pan|We are losing|So comment|favorite|and subscribe|because in part three|it's our last stand"]
T=json.load(open(W+'/tokens.json'));out=np.zeros(int(D*SR));words=[];lines=[];l=0
for p,t0 in enumerate(AT):
    x,sr=sf.read(f'{W}/p{p+1}.wav');assert sr==SR;m=int(t0*SR);assert abs(out[m:m+len(x)]).max()==0;out[m:m+len(x)]=x
    tk=[]
    for w,t in T[p]:tk+=[t,t+.09] if w.lower()=='gonna' else [t]
    ls=[s.split() for s in X[p].split('|')];assert sum(map(len,ls))==len(tk),(p,sum(map(len,ls)),len(tk));i=0;end=len(x)/SR
    for w in ls:
        a=i
        for z in w:words.append(dict(w=z,s=round(t0+tk[i],3),e=round(t0+(tk[i+1]-.01 if i+1<len(tk) else end),3),l=l));i+=1
        lines.append(dict(t=' '.join(w),s=words[-len(w)]['s'],e=words[-1]['e']));l+=1
sf.write(OUT+'/voice.wav',out,SR,subtype='FLOAT');json.dump(dict(dur=D,lines=lines,words=words),open(OUT+'/words.json','w'));print([(q['t'],q['s']) for q in lines])
