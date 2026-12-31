# the narrator. several takes of every line, the clearest and liveliest one wins, and every word gets its real start time
import sys,json,re,glob,difflib,numpy as np,soundfile as sf,sherpa_onnx as so
from scipy.signal import resample_poly,butter,sosfilt,sosfiltfilt
W,P=sys.argv[1],sys.argv[2];part,parts=int(sys.argv[3]),int(sys.argv[4])
# what is said, gap after, speed
L=[("In this town, everybody has a number over their head.",.30,1.10),
("It's how strong you are.",.42,1.08),
("The baker is a thirty.",.26,1.10),
("My mom is a forty-one.",.42,1.10),
("And Brock is a ninety!",.22,1.08),("He tells everyone. Twice.",.48,1.05),
("And me?",.38,1.0),("I'm a zero.",.70,.98),
("Even the crab is a one.",.95,1.06),
("So everybody called me Zero.",.38,1.08),
("Brock ate my lunch, every single day.",.55,1.10),
("So I tried to make my number go up.",.36,1.12),
("I did one push-up.",.30,1.08),("The dock broke!",.75,1.05),
("I pulled up the big anchor.",.30,1.10),("And the chain snapped!",.75,1.05),
("So I painted a nine, and held it next to my zero.",.55,1.12),
("Then it rained.",.80,1.0),
("Everybody laughed.",.75,1.0),
("Then one night, the sea went quiet.",.60,.98),
("And something stood up.",.90,.94),
("He was taller than the lighthouse!",.35,1.06),
("And his number was, nine hundred ninety-nine.",.60,1.04),
("Brock ran right at him!",.45,1.10),("The giant flicked him over the bakery.",.75,1.08),
("Everybody ran away.",.45,1.06),
("But there was still a little kid on the dock.",.45,1.04),
("So I ran out, and stood in front of her.",.70,1.0),
("The giant looked at my zero. And he laughed.",.55,1.04),
("Then he swung.",2.0,.95),
("And his hand broke.",.70,.96),
("I felt, nothing.",.75,1.0),
("See, the numbers only go up to nine hundred ninety-nine.",.32,1.12),
("After that, they start over.",.80,1.02),
("I was never a zero.",.50,.98),
("I was a thousand!",1.0,.94),
("Now Brock brings me lunch.",.50,1.08),
("And nothing can hurt me.",.45,1.04),
("Except that crab.",.95,1.0),
("Wait a second.",.45,1.0),("The crab is a one!",1.7,1.0),
("Like and subscribe!",0,1.02)]# the last line is said after the story, at END
d=glob.glob(W+'/m2/*/')[0];sm=so.OfflineTtsSupertonicModelConfig(d+'duration_predictor.int8.onnx',d+'text_encoder.int8.onnx',d+'vector_estimator.int8.onnx',d+'vocoder.int8.onnx',d+'tts.json',d+'unicode_indexer.bin',d+'voice.bin')
norm=lambda s:re.sub(r'[^a-z0-9 ]','',s.lower().replace('-',' ')).split()
NUM={'thirty':'30','ninety':'90','zero':'0','one':'1','nine':'9'}
def canon(ws):
    s=' '.join(ws);s=s.replace('nine hundred ninety nine','999').replace('nine hundred and ninety nine','999').replace('forty one','41').replace('a thousand','1000').replace('a 1000','1000');return[NUM.get(w,w) for w in s.split()]
def trim(a,sr):
    n=int(.01*sr);e=np.sqrt(np.convolve(a**2,np.ones(n)/n,'same'));ix=np.where(e>.010*max(1,np.abs(a).max()/.5))[0];a=a[max(0,ix[0]-int(.012*sr)):ix[-1]+int(.05*sr)].copy();k=int(.008*sr);a[:k]*=np.linspace(0,1,k);a[-k:]*=np.linspace(1,0,k);return a
def f0(x):
    o=[];x=x/np.abs(x).max()
    for i in range(0,len(x)-800,160):
        w=x[i:i+800]*np.hanning(800)
        if np.sqrt((w**2).mean())<.03:continue
        a=np.correlate(w,w,'full')[799:];a/=a[0]+1e-9;l=40+np.argmax(a[40:200])
        if a[l]>.5:o.append(16000/l)
    return np.array(o)
ONLY=[int(x) for x in sys.argv[5:]] if part>=0 else [];n_=-1
if part>=0:
    tts=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(supertonic=sm,num_threads=1)))
    q=glob.glob(W+'/pk/*/')[0];rec=so.OfflineRecognizer.from_transducer(encoder=q+'encoder.int8.onnx',decoder=q+'decoder.int8.onnx',joiner=q+'joiner.int8.onnx',tokens=q+'tokens.txt',num_threads=1,model_type='nemo_transducer')
    for i,(txt,gap,sp) in enumerate(L):
        if ONLY and i not in ONLY:continue
        n_+=1
        if n_%parts!=part:continue
        best=None
        for k in range(7):
            g=so.GenerationConfig();g.sid=5;g.speed=sp*(1+.015*((k%3)-1));g.num_steps=16;g.extra={'lang':'en','seed':str(100+k)}
            a=tts.generate(txt,g);sr=a.sample_rate
            if len(a.samples)<4000 or np.abs(a.samples).max()<.02:continue
            x=trim(np.array(a.samples),sr);y=resample_poly(x,160,441).astype('float32')
            s=rec.create_stream();s.accept_waveform(16000,np.concatenate([np.zeros(3200,'float32'),y,np.zeros(4800,'float32')]));rec.decode_stream(s);r=s.result
            ok=difflib.SequenceMatcher(None,canon(norm(txt)),canon(norm(r.text))).ratio();p=f0(y);st=12*np.log2(p/np.median(p)) if len(p)>4 else np.zeros(2);rg=np.percentile(st,92)-np.percentile(st,8)
            sc=ok*10+min(rg,9)*.25-(max(0,rg-12)*.3)-.35*max(0,abs(12*np.log2((np.median(p) if len(p) else 60)/122))-1)
            if best is None or sc>best[0]:best=(sc,ok,rg,x,r.text,list(r.tokens),[t-.2 for t in r.timestamps],np.median(p) if len(p) else 0)
        np.save(W+f'/takes/{i}.npy',best[3]);json.dump(dict(ok=best[1],rg=float(best[2]),txt=best[4],tok=best[5],ts=best[6],p=float(best[7])),open(W+f'/takes/{i}.json','w'))
        print(i,'%.2f range %.1f pitch %.0f %.2fs'%(best[1],best[2],best[7],len(best[3])/44100),best[4],flush=True)
else:
    # put the takes in a row, clean them up, and share out the words
    D=90.0;END=90.03;ALL=92.4;up=1.20;TK=[np.load(W+f'/takes/{i}.npy') for i in range(len(L))];J=[json.load(open(W+f'/takes/{i}.json')) for i in range(len(L))];last=len(L)-1;KEEP=json.load(open(P+'/audio/words.json'))['lines'] if 'keep' in sys.argv else None# keep: new sound, same seconds, so the pictures still fit
    sr=44100;n0=int(sr*.12);dur=sum(len(x) for x in TK[:last])/sr;gaps=[g for _,g,_ in L[:last]]+[0];fixed={i for i,g in enumerate(gaps) if g>=1.6}
    # speak a touch quicker or slower with the pitch kept, so the film is exactly 90 seconds
    from subprocess import run
    st=float(sys.argv[5]) if len(sys.argv)>5 else 1.0;out=[np.zeros(n0)];lines=[];words=[]
    left=D-.12-dur/st;fx=sum(gaps[i] for i in fixed);k=(left-fx)/(sum(gaps)-fx);print('talking %.1fs, pauses x%.2f'%(dur/st,k))
    for i,(txt,gap,_) in enumerate(L):
        if i==last:z=np.concatenate(out);n=int(END*sr);out=[np.pad(z,(0,max(0,n-len(z))))[:n]]
        if KEEP:z=np.concatenate(out);n=int(round(KEEP[i]['s']*sr));out=[np.pad(z,(0,max(0,n-len(z))))[:n]]
        x=TK[i];x=x*(.11/np.sqrt((x[np.abs(x)>.02]**2).mean()))
        sf.write(W+'/takes/a.wav',x,sr);run(['ffmpeg','-v','error','-y','-i',W+'/takes/a.wav','-af',f'asetrate={sr*up:.0f},aresample={sr},atempo={st/up:.5f}',W+'/takes/b.wav'],check=True);y,_=sf.read(W+'/takes/b.wav')
        t=sum(map(len,out))/sr;ws=re.sub(r'forty-one','forty-one',txt).split();N=len(ws)
        # real starts: tokens that begin a word
        tk,ts=J[i]['tok'],J[i]['ts'];hw=[];
        for a,b in zip(tk,ts):
            if a.startswith(' ') or a.startswith('\u2581') or not hw:hw.append([a.strip(' \u2581'),b])
            else:hw[-1][0]+=a
        cl=lambda w:re.sub(r'[^a-z0-9]','',w.lower());A=[cl(w) for w in ws];H=[cl(w[0]) for w in hw];st_=[None]*N
        for b in difflib.SequenceMatcher(None,A,H).get_matching_blocks():
            for q in range(b.size):st_[b.a+q]=hw[b.b+q][1]/st
        st_[0]=0.;L_=len(y)/sr;wt=[len(a)+1.5+(1.5 if w[-1] in ',.!?' else 0) for a,w in zip(A,ws)]
        q=0
        while q<N:
            if st_[q] is None:
                e=q
                while e<N and st_[e] is None:e+=1
                a0=st_[q-1];b0=st_[e] if e<N else L_-.04;tot=sum(wt[q-1:e]);c=a0
                for z in range(q,e):c+=(b0-a0)*wt[z-1]/tot;st_[z]=c
                q=e
            q+=1
        for z in range(1,N):st_[z]=max(st_[z],st_[z-1]+.05)
        for z in range(N):
            e=st_[z+1] if z<N-1 else L_-.03;words.append(dict(w=re.sub(r'[,.!?]+$','',ws[z]),s=round(t+st_[z],3),e=round(t+e,3),l=i))
        lines.append(dict(t=txt,s=round(t,3),e=round(t+L_,3)));out+=[y,np.zeros(int(sr*(gap if i in fixed else gap*k)))]
    x=np.concatenate(out);x=np.pad(x,(0,max(0,int(ALL*sr)-len(x))))[:int(ALL*sr)]
    # warmth, clearness, and an even level
    x=sosfiltfilt(butter(2,85,'high',fs=sr,output='sos'),x);pr=sosfilt(butter(1,[2600,6500],'band',fs=sr,output='sos'),x);air=sosfilt(butter(1,8500,'high',fs=sr,output='sos'),x);lo=sosfilt(butter(1,[130,260],'band',fs=sr,output='sos'),x);x=x+.38*pr+.45*air+.12*lo
    e=np.sqrt(sosfilt(butter(1,12,'low',fs=sr,output='sos'),x**2).clip(1e-9));th=.09;g=np.where(e>th,(th/e)**.45,1.);g=sosfiltfilt(butter(1,20,'low',fs=sr,output='sos'),g);x=x*g;x=np.tanh(x*1.6/np.percentile(np.abs(x),99.8))*.85
    sf.write(P+'/audio/voice.wav',x,sr);KEEP or json.dump(dict(dur=ALL,lines=lines,words=words),open(P+'/audio/words.json','w'));[print(i,l['s'],l['e'],l['t']) for i,l in enumerate(lines)]
