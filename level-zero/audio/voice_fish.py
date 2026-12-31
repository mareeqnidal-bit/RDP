# the narrator, read by the user's own Fish Audio takes (three mp3 files). every line is put on its picture, every word gets its real start time
# python voice_fish.py WORKDIR(p1.wav p2.wav p3.wav, words-in.json, tokens.json) OUTDIR
import sys,json,subprocess,numpy as np,soundfile as sf
W,OUT=sys.argv[1:3];SR=44100;ALL=92.4;SLOW=1.10
O=json.load(open(W+'/words-in.json'));T=json.load(open(W+'/tokens.json'));PART=[range(0,16),range(16,30),range(30,42)]
HIT={4:-1,13:-1,15:-1,22:-3,30:-1,33:-1,35:-1,40:-1}# words that have something happen on them
out=np.zeros(int(ALL*SR));lines=[];words=[];prev=0
for p,R in enumerate(PART):
    x,sr=sf.read(f'{W}/p{p+1}.wav');n=int(.02*sr);e=np.sqrt(np.convolve(x**2,np.ones(n)/n,'same'));tk=[]
    for w,t in T[p]:
        if w.startswith('999'):tk+=[t,t+.42,t+.80]
        else:tk.append(t)
    LW=[[w for w in O['words'] if w['l']==i] for i in R];assert sum(map(len,LW))==len(tk),(p,sum(map(len,LW)),len(tk))
    k=0;st=[]
    for ws in LW:st.append(k);k+=len(ws)
    cut=[0]
    for a in st[1:]:t=tk[a];i=int((t-.20)*sr);j=int((t+.07)*sr);cut.append(i+int(np.argmin(e[i:j])))
    cut.append(len(x))
    for q,i in enumerate(R):
        ws=LW[q];y=x[cut[q]:cut[q+1]].copy();h=e[cut[q]:cut[q+1]];on=np.flatnonzero(h>.012*e.max());a=max(0,on[0]-int(.012*sr));b=min(len(y),on[-1]+int(.04*sr));y=y[a:b];f=int(.008*sr);y[:f]*=np.linspace(0,1,f);y[-f:]*=np.linspace(1,0,f)
        o=O['lines'][i];r=float(np.clip((o['e']-o['s'])/(len(y)/sr),1,SLOW))
        y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(sr),'-ac','1','-i','-','-af',f'atempo={1/r:.5f}','-f','f32le','-'],input=y.astype('<f4').tobytes(),capture_output=True,check=True).stdout,'<f4').astype(float);L=len(y)/sr
        s=[max(0,(t-(cut[q]+a)/sr))*r for t in tk[st[q]:st[q]+len(ws)]];s[0]=0
        for z in range(1,len(s)):s[z]=max(s[z],s[z-1]+.05)
        d=np.array([w['s']-v for w,v in zip(ws,s)]);g=np.ones(len(d));g[0]=2
        if i in HIT:g[HIT[i]]=3*len(d)
        c=np.argsort(d);off=d[c][np.searchsorted(np.cumsum(g[c]),g.sum()/2)]
        if i==0:off=.16# the first word comes right away
        nx=O['lines'][i+1]['s'] if i<41 else ALL-.15;t0=float(np.clip(off,o['s'],o['s']+(.9 if i in HIT else .35)));t0=max(min(t0,nx-L-.05),prev+.06)
        m=int(t0*sr);y*=.12/np.sqrt((y[np.abs(y)>.02]**2).mean());out[m:m+len(y)]+=y[:len(out)-m];prev=t0+L
        for z,w in enumerate(ws):words.append(dict(w=w['w'],s=round(t0+s[z],3),e=round(t0+(s[z+1] if z<len(s)-1 else L-.03),3),l=i))
        lines.append(dict(t=o['t'],s=round(t0,3),e=round(t0+L,3)));print(i,'%.2f (was %.2f) %.2fs x%.2f'%(t0,o['s'],L,r),'off by',[round(v,2) for v in (np.array(s)+t0-[w['s'] for w in ws])])
out=np.tanh(out*1.5/np.percentile(np.abs(out),99.8))*.85
sf.write(OUT+'/voice.wav',out,SR);json.dump(dict(dur=ALL,lines=lines,words=words),open(OUT+'/words.json','w'))
