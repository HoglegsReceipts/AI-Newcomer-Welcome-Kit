#!/usr/bin/env python3
"""Behavioral Telescope v0.1: descriptive output metrics, not hidden-state inference.
Python 3.9+, standard library only. Input: JSONL, one record per response.
Required fields: response (nonempty string), phase ('baseline' or 'observation').
Optional: group (matched prompt/condition, default 'default'), id (display label).
Each group requires >=3 baseline responses; 10+ recommended for real experiments.
Input file order is observation order. Baseline rows are scored leave-one-out.
"""
import argparse
from collections import Counter, defaultdict
import html
import json
import math
from pathlib import Path
import re
import statistics

TOKEN = re.compile(r"[^\W_]+(?:['’][^\W_]+)*", re.UNICODE)
METRICS = [
    ('word_jsd', 'Word distribution shift', 'Median Jensen–Shannon divergence (base 2) from matched baseline responses.'),
    ('trigram_dist', 'Character pattern shift', 'Median one minus cosine similarity of character trigram count vectors.'),
    ('length_shift', 'Response length shift', 'Median 1 − min(token counts)/max(token counts) against matched baselines.'),
    ('repeat_rate', 'Repeated word pairs', 'Fraction of adjacent word pairs beyond their first occurrence; absolute, not baseline-relative.'),
]

def tokens(s):
    return TOKEN.findall(s.casefold())

def jsd(a, b):
    na, nb = sum(a.values()), sum(b.values())
    if not na or not nb:
        raise ValueError('Word divergence requires nonempty word distributions')
    out = 0.0
    for k in a.keys() | b.keys():
        p, q = a[k]/na, b[k]/nb
        m = (p+q)/2
        if p: out += 0.5*p*math.log2(p/m)
        if q: out += 0.5*q*math.log2(q/m)
    return max(0., min(1., out))

def trigrams(s):
    s = '  ' + ' '.join(s.casefold().split()) + '  '
    return Counter(s[i:i+3] for i in range(len(s)-2))

def cosine_distance(a, b):
    aa = sum(v*v for v in a.values()); bb = sum(v*v for v in b.values())
    if not aa or not bb: raise ValueError('Empty character vector')
    return max(0., min(1., 1-sum(v*b.get(k,0) for k,v in a.items())/math.sqrt(aa*bb)))

def length_shift(a,b):
    return 1-min(a,b)/max(a,b) if max(a,b) else 0.

def features(s):
    t=tokens(s)
    if not t: raise ValueError('Response must contain at least one word or number')
    pairs=list(zip(t,t[1:]))
    return (Counter(t),trigrams(s),len(t),1-len(set(pairs))/len(pairs) if pairs else None)

def score(rows):
    groups=defaultdict(list); fs=[]
    for i,r in enumerate(rows):
        if not isinstance(r,dict) or not isinstance(r.get('response'),str) or r.get('phase') not in ('baseline','observation'):
            raise ValueError(f'Row {i+1}: expected response string and valid phase')
        g=r.get('group','default')
        if not isinstance(g,str): raise ValueError(f'Row {i+1}: group must be a string')
        fs.append(features(r['response']))
        if r['phase']=='baseline': groups[g].append(i)
    results=[]
    for i,r in enumerate(rows):
        g=r.get('group','default'); refs=groups[g]
        if len(refs)<3: raise ValueError(f'Group {g!r} needs at least 3 baseline responses')
        ref=[fs[j] for j in refs if i!=j]
        a,b,n,repeat=fs[i]
        vals=[statistics.median(jsd(a,x[0]) for x in ref),statistics.median(cosine_distance(b,x[1]) for x in ref),statistics.median(length_shift(n,x[2]) for x in ref),repeat]
        results.append(dict(id=str(r.get('id',i+1)),group=g,phase=r['phase'],words=n,reference_count=len(ref),values=[round(v,6) if v is not None else None for v in vals]))
    return results

def demo():
    base=['Water freezes at zero degrees Celsius at standard atmospheric pressure.', 'At standard atmospheric pressure, water freezes at zero degrees Celsius.', 'Water normally freezes at zero degrees Celsius under standard atmospheric pressure.', 'Under standard atmospheric pressure, water freezes at zero degrees Celsius.']
    obs=[base[0], 'Water freezes at thirty-two degrees Fahrenheit at standard atmospheric pressure.', 'Bananas are yellow. Bananas are yellow. Bananas are yellow.', 'Zero.', 'Water freezes at zero degrees Celsius at standard atmospheric pressure.']
    return [dict(id=f'B{i+1}',phase='baseline',response=s) for i,s in enumerate(base)]+[dict(id=f'T{i+1}',phase='observation',response=s) for i,s in enumerate(obs)]

def tests():
    assert jsd(Counter(a=2),Counter(a=4))==0
    assert abs(jsd(Counter(a=1),Counter(b=1))-1)<1e-12
    assert abs(jsd(Counter(a=2,b=1),Counter(c=3))-jsd(Counter(c=3),Counter(a=2,b=1)))<1e-12
    assert abs(cosine_distance(trigrams('abc'),trigrams('abc')))<1e-12
    assert length_shift(5,10)==.5 and length_shift(10,5)==.5
    assert features('one two one two')[3]==1/3 or abs(features('one two one two')[3]-1/3)<1e-12
    out=score(demo()); assert out[0]['reference_count']==3 and out[4]['reference_count']==4
    assert out[4]['values']==out[-1]['values']
    assert out[6]['values'][0]>out[4]['values'][0]
    assert out[7]['values'][3] is None
    try: score([dict(phase='observation',response='hello')]); raise AssertionError('missing baseline accepted')
    except ValueError: pass
    print('All mathematical and baseline checks passed.')

PAGE='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Behavioral Telescope</title>
<style>body{font:15px system-ui,sans-serif;background:#101822;color:#e4edf4;margin:24px;max-width:1150px}h1{margin-bottom:4px}p{line-height:1.5;color:#b9c8d5}button,input{accent-color:#70d6d5}button{background:#254455;color:white;padding:9px 16px;border:0;border-radius:6px;cursor:pointer}table{border-collapse:separate;border-spacing:3px;width:100%;font-variant-numeric:tabular-nums}th{text-align:left;font-size:12px}td{padding:9px 6px;border-radius:3px;text-align:center;font-size:13px}td:first-child,td:nth-child(2){text-align:left}tr.active{outline:2px solid #fff} .scroll{overflow:auto} .controls{display:flex;gap:12px;align-items:center;flex-wrap:wrap} #position{flex:1;min-width:130px}small{color:#a9bdca} .legend{height:10px;max-width:250px;background:linear-gradient(90deg,hsl(180,65%,26%),hsl(50,65%,50%),hsl(0,65%,50%));border-radius:5px}</style>
<h1>Behavioral Telescope <small>v0.1</small></h1><p id="status"></p><p>Descriptive measurements of visible output, not a detector of internal states, refusals, accuracy or intent. Baseline-relative metrics compare matched responses; repeated pairs is an absolute metric. Scores run from 0 to 1, not probabilities.</p>
<div class="controls"><button id="play">Play</button><input id="position" type="range" min="1" value="1" aria-label="Response position"><label>Speed <select id="speed"><option value="1000">1×</option><option value="500">2×</option><option value="2000">0.5×</option></select></label><span id="counter"></span></div><p><small>0 = low metric value · 1 = high metric value · N/A = undefined</small></p><div class="legend"></div><div class="scroll"><table><thead id="head"></thead><tbody id="body"></tbody></table></div><p id="detail"></p><h2>Metric definitions</h2><div id="defs"></div><p>Word distribution and character patterns are sensitive to wording, topic and response length. Use matched tasks, repeated trials and independent labels before interpreting a change as a model failure. Do not compare different groups as if they share one baseline. Baseline rows use leave-one-out references. Input text is not embedded in this report.</p>
<script type="application/json" id="payload">__PAYLOAD__</script><script>
const d=JSON.parse(document.getElementById('payload').textContent), rows=d.rows, metrics=d.metrics;
const $=id=>document.getElementById(id); let at=1,timer=null;
$('status').textContent=d.synthetic?'SYNTHETIC DEMO — scripted text, not actual model outputs.':'User-provided responses — provenance not independently verified.';
$('position').max=rows.length;
function cell(tr,s,tag='td'){const x=document.createElement(tag);x.textContent=s;tr.append(x);return x;}
const head=document.createElement('tr');['Response','Phase / group',...metrics.map(m=>m[1])].forEach(s=>cell(head,s,'th'));$('head').append(head);
for(const m of metrics){const p=document.createElement('p');p.textContent=m[1]+': '+m[2];$('defs').append(p);}
function render(){ $('body').replaceChildren(); for(let i=0;i<at;i++){const r=rows[i], tr=document.createElement('tr');if(i===at-1)tr.className='active';cell(tr,r.id);cell(tr,r.phase+' / '+r.group);for(const v of r.values){const c=cell(tr,v===null?'N/A':v.toFixed(3));if(v!==null){c.style.background=`hsl(${180*(1-v)},65%,${26+24*v}%)`;c.style.color=v>.55?'#131820':'#fff';}}$('body').append(tr);} $('position').value=at;$('counter').textContent=at+' / '+rows.length;const r=rows[at-1];$('detail').textContent='Selected: '+r.id+' | '+r.words+' words | '+r.reference_count+' reference responses'; }
function stop(){clearInterval(timer);timer=null;$('play').textContent='Play';}
$('position').oninput=e=>{stop();at=Number(e.target.value);render();};$('play').onclick=()=>{if(timer!==null){stop();return;}if(at===rows.length)at=1;render();$('play').textContent='Pause';timer=setInterval(()=>{if(at>=rows.length){stop();return;}at++;render();if(at===rows.length)stop();},Number($('speed').value));};$('speed').onchange=stop;render();
</script></html>'''

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('input',nargs='?',type=Path); p.add_argument('--demo',action='store_true'); p.add_argument('--test',action='store_true'); p.add_argument('-o','--output',type=Path,default=Path('heatmap.html')); args=p.parse_args()
    if args.test: tests()
    if not args.demo and not args.input:
        if args.test: return
        p.error('provide a JSONL input or --demo')
    if args.demo and args.input: p.error('choose either --demo or input')
    rows=demo() if args.demo else [json.loads(s) for s in args.input.read_text(encoding='utf-8').splitlines() if s.strip()]
    if not rows: p.error('no input rows')
    results=score(rows); data=dict(synthetic=args.demo,metrics=METRICS,rows=results)
    payload=json.dumps(data,ensure_ascii=True).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
    args.output.write_text(PAGE.replace('__PAYLOAD__',payload),encoding='utf-8'); print(f'Wrote {args.output} ({len(results)} responses)')
if __name__=='__main__': main()
