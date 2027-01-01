# the narrator: the user's own four Fish Audio takes, each one whole and untouched. they only get a start time; the film follows them
# python voice.py WORKDIR(p1..p4.wav tokens.json) OUTDIR
import sys,json,numpy as np,soundfile as sf
W,OUT=sys.argv[1:3];SR=44100;D=90.0;AT=[.3,24.3,40.6,65.0]
X=["In this town there's an army trying to get us|10,000 soldiers|And on our side there's only me|But every time you subscribe|you join the war|Every time you like|you become an archer|If you share|you become a titan|And if you use this sound|you become a Dark Lord|Only 50 Dark Lords can exist|But if you do all four|you become the Lord of War|And only 10 people can ever be one",
'Last night the army came|I stood at the gate with a wooden sword|It was a stick|I looked behind me|Nobody|just my little brother holding a frying pan|The ground started shaking|10,000 soldiers started running|I closed my eyes|And then I heard it|Ding',
'Somebody subscribed|A soldier landed right next to me|Then a hundred more|Somebody liked|The whole sky turned into arrows|Somebody shared|And a titan stepped over the town|He kicked their catapult into the ocean|Then somebody used the sound|Everything went dark|A Dark Lord walked out of the smoke|and their whole front line ran home',
'We were winning|until their king stood up|He was bigger than the titan|He broke our wall with one finger|Then one person did all four|The sky cracked open|The Lord of War came down|and the king dropped his sword|We won|but there are 10 thrones on that hill|Nine of them are still empty|And the army is coming back tonight|So which one are you']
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
