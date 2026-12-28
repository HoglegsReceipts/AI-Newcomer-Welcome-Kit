"""Adaptive Spectral Mapper v0.3. Offline, Python standard library only.
Run python mapper.py, or python mapper.py --input text.txt --out results.
Outputs an interactive, self-contained HTML map, CSV and JSON. No model internals inferred.
"""
import argparse, csv, json, math, re, statistics, hashlib
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOKEN = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.UNICODE)
PHRASE = re.compile(r"\b(?:i(?:['’]m| am) sorry|i (?:can['’]t|cannot|can not)|unable to assist|i must decline)\b", re.I)
STOP = set('the a an and or but in on at to for of with is it this that are was be as i you he she we they have has had do so if by from up about into then its my your our his her their what which there when where how all more also just can will would could should may might shall been being some any each than over after'.split())
FEATURES = ['entropy','unique_ratio','word_length','repetition','bigram_entropy']
LABELS = ['Word entropy','Unique ratio','Word length','Repetition','Bigram entropy']
FLOORS = [.15,.04,.20,.04,.15]  # engineering choices, not calibrated

def tokens(text): return [m.group().casefold() for m in TOKEN.finditer(text)]
def entropy(seq):
    n=len(seq)
    return -sum((c/n)*math.log2(c/n) for c in Counter(seq).values()) if n else 0.0

def jsd(a,b):
    """Jensen-Shannon divergence in bits, [0,1]; undefined if either sample empty."""
    na,nb=sum(a.values()),sum(b.values())
    if not na or not nb: return None
    v=0.0
    for k in a.keys() | b.keys():
        p,q=a[k]/na,b[k]/nb; m=(p+q)/2
        if p: v+=.5*p*math.log2(p/m)
        if q: v+=.5*q*math.log2(q/m)
    return max(0.,min(1.,v))

def features(t):
    n=len(t); hist=deque(); counts=Counter(); repeat=0
    for w in t:
        repeat+=int(counts[w]>0); hist.append(w); counts[w]+=1
        if len(hist)>20:
            old=hist.popleft(); counts[old]-=1
    return [entropy(t),len(set(t))/n,sum(map(len,t))/n,repeat/max(n-1,1),entropy(list(zip(t,t[1:])))]

def robust_ref(samples):
    center=[statistics.median(x) for x in zip(*samples)]
    scale=[max(f,1.4826*statistics.median(abs(x-c) for x in col)) for c,col,f in zip(center,zip(*samples),FLOORS)]
    return center,scale

def network(t,vocab,radius=5):
    ids={w:i for i,w in enumerate(vocab)}; count=Counter(); total=0
    for i,a in enumerate(t):
        if a not in ids: continue
        for b in t[i+1:i+radius+1]:
            if b not in ids: continue
            count[tuple(sorted((ids[a],ids[b])))]+=1; total+=1
    return [[a,b,c/total] for (a,b),c in count.most_common(32)] if total else []

def analyze(text,window=80,stride=20,history=12,min_ref=4,scales=(24,48,96),max_frames=400):
    matches=list(TOKEN.finditer(text)); t=[m.group().casefold() for m in matches]
    if len(t)<window: raise ValueError(f'Need at least {window} words; got {len(t)}.')
    ends=list(range(window,len(t)+1,stride))
    if ends[-1]!=len(t): ends.append(len(t))
    if len(ends)>max_frames: raise ValueError(f'{len(ends)} frames exceeds {max_frames}; increase --stride or --max-frames.')
    vocab=[w for w,c in Counter(w for w in t if len(w)>2 and w not in STOP).most_common(24)]
    frames=[]; distributions=[]; fixed_samples=[]
    for i,end in enumerate(ends):
        start=end-window; chunk=t[start:end]; raw=features(chunk); dist=Counter(chunk)
        # choose previous reference windows without overlap with current or one another
        selected=[]; cutoff=start
        for j in range(i-1,-1,-1):
            if frames[j]['end']<=cutoff:
                selected.append(j); cutoff=frames[j]['start']
                if len(selected)>=history: break
        center=scale=z=fixed_z=None
        if len(selected)>=min_ref:
            center,scale=robust_ref([frames[j]['raw'] for j in selected]); z=[(x-c)/s for x,c,s in zip(raw,center,scale)]
            if not fixed_samples: fixed_samples=[frames[j]['raw'] for j in selected]
        if fixed_samples:
            fc,fs=robust_ref(fixed_samples); fixed_z=[(x-c)/s for x,c,s in zip(raw,fc,fs)]
        # Adjacent, nonoverlapping windows at each scale. No future observations.
        shifts=[jsd(Counter(t[end-2*k:end-k]),Counter(t[end-k:end])) if end>=2*k else None for k in scales]
        rec=[None if end0>start else 1-jsd(distributions[j],dist) for j,end0 in enumerate(ends[:i])]
        best=max(((val,j) for j,val in enumerate(rec) if val is not None),default=None)
        snippet=text[matches[start].start():matches[end-1].end()]
        frames.append(dict(start=start,end=end,raw=raw,center=center,scale=scale,z=z,fixed_z=fixed_z,reference_indices=selected,score=sum(map(abs,z))/len(z) if z is not None else None,shifts=shifts,recurrence=rec,best=[best[1],best[0]] if best else None,edges=network(chunk,vocab),phrase=bool(PHRASE.search(snippet)),preview=' '.join(snippet.split())[:240]))
        distributions.append(dist)
    return dict(version='0.3',source_sha256=hashlib.sha256(text.encode()).hexdigest(),word_count=len(t),window=window,stride=stride,history=history,min_ref=min_ref,scales=list(scales),labels=LABELS,features=FEATURES,floors=FLOORS,vocab=vocab,frames=frames)

def self_test():
    assert entropy('abcd')==2 and entropy('aaaa')==0
    assert jsd(Counter('aaaa'),Counter('bbbb'))==1
    assert jsd(Counter('abab'),Counter('baba'))==0
    assert abs(jsd(Counter('aab'),Counter('bbb'))-jsd(Counter('bbb'),Counter('aab')))<1e-12
    assert jsd(Counter(),Counter('a')) is None
    a='alpha beta gamma delta '*140; b='orange pear peach plum '*40
    d=analyze(a+b+a,window=40,stride=20,scales=(20,40,80))
    assert d['frames'][0]['z'] is None
    assert any(f['shifts'][0]==1 for f in d['frames'])
    for i,f in enumerate(d['frames']):
        cutoff=f['start']
        for j in f['reference_indices']:
            assert d['frames'][j]['end']<=cutoff; cutoff=d['frames'][j]['start']
        for j,r in enumerate(f['recurrence']):
            assert (r is None)==(d['frames'][j]['end']>f['start'])
    assert d['frames'][-1]['best'][1]==1
    assert d['frames'][-1]['score']==0
    print('PASS: entropy, JSD, nonoverlapping references, recurrence, synthetic change and recovery.')

HTML = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Adaptive Spectral Mapper</title><style>
*{box-sizing:border-box}body{margin:0;background:#0b1422;color:#e7edf6;font:14px system-ui,sans-serif}main{max-width:1200px;margin:auto;padding:20px}h1{font-size:25px;margin:0 0 5px}h2{font-size:15px;margin:0 0 7px}p{color:#aebed0;margin:6px 0 14px}small{color:#aebed0}.grid{display:grid;grid-template-columns:1.15fr 1fr;gap:12px}.panel{background:#111e30;border:1px solid #27374a;border-radius:12px;padding:12px;min-width:0}canvas{width:100%;height:auto;display:block}.controls{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:16px 0}button,select{background:#203449;border:1px solid #41566e;color:#fff;padding:8px;border-radius:7px;font:inherit}input{flex:1;min-width:100px;accent-color:#4de5ce}.meta{display:flex;gap:20px;flex-wrap:wrap;margin:10px 0}.stat strong{display:block;font-size:21px;color:#fff}.note{font-size:12px;color:#aebed0}.preview{overflow-wrap:anywhere}.legend{height:7px;background:linear-gradient(90deg,#27b6e7,#142339,#ff9a57);border-radius:4px;margin:6px 0}.legend2{height:7px;background:linear-gradient(90deg,#142339,#56e6bd);border-radius:4px;margin:6px 0}@media(max-width:730px){.grid{grid-template-columns:1fr}main{padding:12px}}</style></head><body><main><h1>Behavioral Cartography / Adaptive Spectral Mapper</h1><p>v0.3 · Observable text statistics · Offline playback</p><div class="controls"><button id="play">Play</button><button id="restart">Reset</button><input id="timeline" type="range" min="0" value="0" aria-label="Frame"><select id="rate" aria-label="Playback speed"><option value="600">Slow</option><option value="250" selected>Normal</option><option value="90">Fast</option></select><select id="mode" aria-label="Baseline"><option value="z">Adaptive reference</option><option value="fixed_z">Fixed reference</option></select></div><div class="meta"><div class="stat"><small>Frame</small><strong id="frame"></strong></div><div class="stat"><small>Word range</small><strong id="range"></strong></div><div class="stat"><small>Deviation (selected reference)</small><strong id="score"></strong></div><div class="stat"><small>Closest prior window</small><strong id="best"></strong></div></div><div class="grid"><section class="panel"><h2>01 / Moving behavioral spectrum</h2><canvas id="spectrum" width="660" height="260" aria-label="Signed robust deviations"></canvas><div class="legend"></div><small>−3 or lower / 0 / +3 or higher; gray = insufficient reference.</small></section><section class="panel"><h2>02 / Multi-scale lexical change</h2><canvas id="change" width="570" height="260" aria-label="Jensen-Shannon divergence over time"></canvas><small>Adjacent disjoint windows; JSD 0 = identical frequencies, 1 = disjoint.</small></section><section class="panel"><h2>03 / Recurrence map</h2><canvas id="rec" width="580" height="400" aria-label="Similarity between nonoverlapping windows"></canvas><div class="legend2"></div><small>Similarity 0 to 1. Overlapping windows omitted. Axes = frame numbers.</small></section><section class="panel"><h2>04 / Shifting word network</h2><canvas id="net" width="580" height="400" aria-label="Current word co-occurrence network"></canvas><small>Fixed corpus vocabulary; edge strength = local pair share. Up to 32 strongest edges.</small></section></div><section class="panel" style="margin-top:12px"><h2>Current window preview</h2><p id="preview" class="preview"></p><div id="phrase" class="note"></div><p class="note">Descriptive statistics, not evidence of a change in model weights, hidden states or policies. References exclude overlapping windows. Vocabulary is selected retrospectively; similarity reflects lexical distributions, not semantic identity. Input should contain only the intended speaker's output.</p></section></main><script>
const D=__DATA__,F=D.frames,N=F.length;let pos=0,timer=null;const $=s=>document.getElementById(s);$('timeline').max=N-1;const palettes=[[72,219,190],[255,173,88],[166,151,255],[100,180,255]];const dark=[20,35,57];function mix(a,b,t){return `rgb(${a.map((v,i)=>Math.round(v+(b[i]-v)*Math.min(1,Math.max(0,t)))).join(',')})`}function heat(v){return v==null?'#354152':mix(dark,v<0?[39,182,231]:[255,154,87],Math.abs(v)/3)}function ctx(id){let c=$(id),x=c.getContext('2d');x.clearRect(0,0,c.width,c.height);x.font='12px system-ui';x.fillStyle='#aebed0';return [x,c.width,c.height]}function text(x,s,a,b){x.fillStyle='#aebed0';x.fillText(s,a,b)}function draw(){let f=F[pos],mode=$('mode').value;$('timeline').value=pos;$('frame').textContent=`${pos+1} / ${N}`;$('range').textContent=`${f.start+1}–${f.end}`;$('score').textContent=f[mode]?(f[mode].reduce((s,v)=>s+Math.abs(v),0)/f[mode].length).toFixed(2):'warming up';$('best').textContent=f.best?`${f.best[0]+1} · ${f.best[1].toFixed(2)}`:'—';$('preview').textContent=f.preview;$('phrase').textContent=f.phrase?'Phrase detector: match (not scored)':'Phrase detector: no match';let [x,w,h]=ctx('spectrum'),lo=Math.max(0,pos-39),l=126,top=12,rh=40,cw=(w-l-12)/40;D.labels.forEach((label,j)=>{text(x,label,4,top+j*rh+24);for(let k=lo;k<=pos;k++){x.fillStyle=heat(F[k][mode]?.[j]??null);x.fillRect(l+(k-lo)*cw,top+j*rh,cw-1,rh-4)}});text(x,`Frame ${lo+1}`,l,238);text(x,`Current ${pos+1}`,w-102,238);
[x,w,h]=ctx('change');l=35;top=12;let pw=w-l-16,ph=h-48;for(let y=0;y<=4;y++){let yy=top+ph*(1-y/4);x.strokeStyle='#2a3a50';x.beginPath();x.moveTo(l,yy);x.lineTo(w-10,yy);x.stroke();text(x,(y/4).toFixed(2),0,yy+4)}D.scales.forEach((s,j)=>{let p=palettes[j];x.strokeStyle=`rgb(${p})`;x.lineWidth=2;x.beginPath();let active=false;for(let k=lo;k<=pos;k++){let v=F[k].shifts[j];if(v==null){active=false;continue}let xx=l+pw*(k-lo)/39,yy=top+ph*(1-v);if(active)x.lineTo(xx,yy);else x.moveTo(xx,yy);active=true}x.stroke();x.fillStyle=`rgb(${p})`;x.fillRect(l+j*140,h-17,10,10);text(x,`${s} words`,l+15+j*140,h-8)});
[x,w,h]=ctx('rec');let side=Math.min(w-40,h-35),cell=side/N,ox=(w-side)/2,oy=8;x.fillStyle='#172538';x.fillRect(ox,oy,side,side);for(let i=0;i<=pos;i++)for(let j=0;j<i;j++){let v=F[i].recurrence[j];if(v==null)continue;x.fillStyle=mix(dark,[86,230,189],v);x.fillRect(ox+j*cell,oy+i*cell,cell+.15,cell+.15);x.fillRect(ox+i*cell,oy+j*cell,cell+.15,cell+.15)}x.strokeStyle='#f4b66f';x.lineWidth=1;x.strokeRect(ox,oy+pos*cell,side,cell);text(x,'1',ox,oy+side+18);text(x,String(N),ox+side-20,oy+side+18);
[x,w,h]=ctx('net');let n=D.vocab.length,points=D.vocab.map((v,i)=>{let a=2*Math.PI*i/n-Math.PI/2;return [w/2+(w*.36)*Math.cos(a),h/2+(h*.38)*Math.sin(a)]});let active=new Set();f.edges.forEach(([a,b,v])=>{active.add(a);active.add(b);x.strokeStyle=mix(dark,[73,220,190],Math.min(1,Math.sqrt(v*5)));x.lineWidth=.5+10*v;x.beginPath();if(a===b){x.arc(points[a][0]+7,points[a][1],7,0,Math.PI*2)}else{x.moveTo(...points[a]);x.lineTo(...points[b])}x.stroke()});points.forEach(([a,b],i)=>{x.fillStyle=active.has(i)?'#69e0c6':'#435169';x.beginPath();x.arc(a,b,active.has(i)?4:2.5,0,Math.PI*2);x.fill();x.fillStyle=active.has(i)?'#e7edf6':'#8192a7';x.textAlign=a<w/2?'right':'left';x.fillText(D.vocab[i],a+(a<w/2?-8:8),b+4)});x.textAlign='left';}function stop(){clearInterval(timer);timer=null;$('play').textContent='Play'}function play(){if(timer){stop();return}if(pos>=N-1)pos=0;$('play').textContent='Pause';draw();timer=setInterval(()=>{if(pos>=N-1){stop();return}pos++;draw()},Number($('rate').value))}$('play').onclick=play;$('restart').onclick=()=>{stop();pos=0;draw()};$('timeline').oninput=e=>{stop();pos=Number(e.target.value);draw()};$('mode').onchange=draw;$('rate').onchange=()=>{if(timer){stop();play()}};draw();</script></body></html>'''

def save(data,out):
    out.mkdir(parents=True,exist_ok=True)
    payload=json.dumps(data,ensure_ascii=True,allow_nan=False,separators=(',',':'))
    (out/'measurements.json').write_text(payload,encoding='utf8')
    (out/'shifting_heatmap.html').write_text(HTML.replace('__DATA__',payload.replace('<','\\u003c')),encoding='utf8')
    keys=['frame','start_word','end_word','reference_count','score','phrase']+data['features']+['z_'+k for k in data['features']]+['fixed_z_'+k for k in data['features']]+['jsd_'+str(k) for k in data['scales']]
    with (out/'metrics.csv').open('w',newline='',encoding='utf8') as file:
        writer=csv.writer(file);writer.writerow(keys)
        for i,f in enumerate(data['frames']):
            writer.writerow([i+1,f['start']+1,f['end'],len(f['reference_indices']),f['score'],int(f['phrase'])]+f['raw']+(f['z'] or [None]*len(FEATURES))+(f['fixed_z'] or [None]*len(FEATURES))+f['shifts'])

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,default=ROOT/'examples'/'transition.txt');p.add_argument('--out',type=Path,default=ROOT/'results'/'map');p.add_argument('--window',type=int,default=80);p.add_argument('--stride',type=int,default=20);p.add_argument('--history',type=int,default=12);p.add_argument('--max-frames',type=int,default=400);p.add_argument('--self-test',action='store_true');a=p.parse_args()
    if a.self_test: self_test();return
    if a.window<20 or not 1<=a.stride<=a.window or a.history<4 or a.max_frames<1: p.error('window >=20, 1 <= stride <= window, history >=4, max-frames >=1 required')
    try: data=analyze(a.input.read_text(encoding='utf8'),a.window,a.stride,a.history,max_frames=a.max_frames)
    except (OSError,ValueError) as e:p.error(str(e))
    save(data,a.out);print(f"{len(data['frames'])} frames, {data['word_count']} words; outputs in {a.out}")
if __name__=='__main__': main()
