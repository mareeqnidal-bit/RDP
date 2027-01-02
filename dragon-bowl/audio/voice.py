# the narrator: the user's own four Fish Audio takes, each one whole and untouched. they only get a start time; the film follows them
# python voice.py WORKDIR(p1..p4.wav tokens.json) OUTDIR
import sys,json,numpy as np,soundfile as sf
W,OUT=sys.argv[1:3];SR=44100;D=90.0;AT=[.15,25.7,49.5,74.1]
X=["In this town there's a giant food bowl|Every time you subscribe a random food falls in|Every time you like another one spawns|Pizza|Burgers|One time a whole birthday cake|And we never let it run out|Because when the bowl is empty the Dark Dragon smells it|He has red eyes|black wings|and he is always hungry|Last night nobody liked|Nobody subscribed|There was one chicken nugget left|And my little brother ate it",
"The bowl went silent|Then two red eyes opened in the sky|He landed on the bakery and breathed in|Then he burned the entire village|The houses|The school|Even my homework|So not all bad|I threw him my sandwich|He looked at it|He looked at me|And he burned the sandwich|Then he opened his mouth right over my brother|And I had nothing left",
"Then I heard it|Plop|Somebody liked|A hot dog hit him right in the nose|Plop plop|Somebody subscribed|A taco|A frozen pizza|A donut as big as a house|It got stuck on his head|Food rained down on the whole village|and put out every fire|The dragon ate|and ate|and ate|Until he was so fat he couldn't fly",
"So he fell asleep right inside the bowl|Now he's our dragon|He even lets my brother ride him|But this morning I looked in the bowl|There's only one fry left|His stomach just growled|And one red eye is opening|So are you going to feed him"]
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
