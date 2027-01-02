# the narrator: the user's own four Fish Audio takes for part 3, each one whole and untouched. they only get a start time; the film follows them
# python voice.py WORKDIR(p1..p4.wav tokens.json) OUTDIR
import sys,json,numpy as np,soundfile as sf
W,OUT=sys.argv[1:3];SR=44100;D=90.0;AT=[.3,21.9,38.9,62.4]
X=["In this town we are losing the war|The wall is gone|The titans are down|It's just me|my little brother|and a frying pan|But then you guys came back|101 of you liked|so we got 101 archers|66 of you commented|so we got 66 Dark Knights|26 of you favorited|so we got 26 Magic Knights|And 5 of you shared|so we got 5 titans",
"We hit them with everything|But their king just swung his sword|and half of our army was gone|He walked up to me|He lifted his sword|I closed my eyes|Then everything went dark|The fire went out|And the whole enemy army started shaking",
"Somebody was walking out of the dark|Black armor|One purple eye|So much aura|the ground was cracking|They call him|the God of Darkness|There is only one of him|in the whole world|Even the king took a step back|The God of Darkness|lifted his sword|One swing|The king's head broke|And behind him|a whole mountain|split in half",
"We won|Everybody was celebrating|But the God of Darkness wasn't|He just looked at the sky and said|he was the weakest king|Then a giant hand|made of galaxies|ripped the sky open|And a galaxy eye|looked right at me|Like|comment|and subscribe|because part 4 is coming|And so is he"]
T=json.load(open(W+'/tokens.json'));out=np.zeros(int(D*SR));words=[];lines=[];l=0
for p,t0 in enumerate(AT):
    x,sr=sf.read(f'{W}/p{p+1}.wav');assert sr==SR;m=int(round(t0*SR));assert abs(out[m:m+len(x)]).max()==0;out[m:m+len(x)]=x
    tk=[]
    for w,t in T[p]:tk+=[t]
    ls=[s.split() for s in X[p].split('|')];assert sum(map(len,ls))==len(tk),(p,sum(map(len,ls)),len(tk));i=0;end=len(x)/SR
    for w in ls:
        a=i
        for z in w:words.append(dict(w=z,s=round(t0+tk[i],3),e=round(t0+(tk[i+1]-.01 if i+1<len(tk) else end),3),l=l));i+=1
        lines.append(dict(t=' '.join(w),s=words[-len(w)]['s'],e=words[-1]['e']));l+=1
sf.write(OUT+'/voice.wav',out,SR,subtype='FLOAT');json.dump(dict(dur=D,lines=lines,words=words),open(OUT+'/words.json','w'));print([(q['t'],q['s']) for q in lines])
