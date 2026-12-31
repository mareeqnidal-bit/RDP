# the narrator: the user's own Fish Audio takes, sound untouched. each line is put on its second, words get their real start times
# python voice.py WORKDIR(p1.wav p2.wav tokens.json) OUTDIR
import sys,json,numpy as np,soundfile as sf
W,OUT=sys.argv[1:3];SR=44100;D=60.0
S=[("In this town there's a giant jar",.12),("Every time you subscribe a random coin falls in",2.35),("Every time you like another one appears",5.25),("And we need a lot of coins",7.4),("Because when the jar is empty he wakes up",9.25),("The Dark King",11.7),("Last night nobody liked",13.1),("Nobody subscribed",14.75),("The last coin turned to dust",16.3),("And the sky went black",18.6),("He stepped over the wall and ate the clock tower",21.1),("I threw in my lunch money",24.2),("It bounced out",25.65),
("He picked up the whole town and opened his mouth",27.3),("Then I heard it",30.4),("Clink",31.9),("Somebody liked",32.8),("A gold coin",34.0),("It hit him right in the tooth",35.1),("Clink clink",36.8),("Somebody subscribed",37.75),("A frozen coin",39.2),("A fire coin",40.45),("A coin as big as a house",41.6),("The jar filled to the top and pulled him inside",43.6),("I slammed the lid",46.6),("Now he's stuck in there and he's really mad",48.6),("But the jar has a crack",51.6),("And it only needs one more coin",53.3),("So are you going to press it",56.0)]
P=[range(0,13),range(13,30)];T=json.load(open(W+'/tokens.json'));out=np.zeros(int(D*SR));words=[];lines=[]
for p,R in enumerate(P):
    x,sr=sf.read(f'{W}/p{p+1}.wav');n=int(.02*sr);e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'));tk=[]
    for w,t in T[p]:tk+=[t,t+.09] if w.lower()=='gonna' else [t]
    ws=[S[i][0].split() for i in R];assert sum(map(len,ws))==len(tk),(sum(map(len,ws)),len(tk))
    st=np.cumsum([0]+[len(w) for w in ws]);cut=[0]
    for a in st[1:-1]:t=tk[a];i=int((t-.26)*sr);j=int((t+.10)*sr);cut.append(i+int(np.argmin(e[i:j])))
    cut.append(len(x))
    for q,i in enumerate(R):
        y=x[cut[q]:cut[q+1]].copy();h=e[cut[q]:cut[q+1]];on=np.flatnonzero(h>.012*e.max());a=max(0,on[0]-int(.012*sr));b=min(len(y),on[-1]+int(.05*sr));y=y[a:b];f=int(.006*sr);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f);L=len(y)/sr;t0=S[i][1]
        if lines:assert t0>=lines[-1]['e'],(i,t0,lines[-1])
        m=int(t0*sr);out[m:m+len(y)]+=y;s=[max(0,t-(cut[q]+a)/sr) for t in tk[st[q]:st[q+1]]];s[0]=0
        for z,w in enumerate(ws[q]):words.append(dict(w=w,s=round(t0+s[z],3),e=round(t0+(s[z+1] if z<len(s)-1 else L-.03),3),l=i))
        lines.append(dict(t=S[i][0],s=t0,e=round(t0+L,3)));print(i,t0,round(t0+L,2),' '.join(f'{w}@{t0+v:.2f}' for w,v in zip(ws[q],s)))
sf.write(OUT+'/voice.wav',out,SR);json.dump(dict(dur=D,lines=lines,words=words),open(OUT+'/words.json','w'))
