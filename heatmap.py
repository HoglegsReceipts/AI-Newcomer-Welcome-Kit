"""Behavioral Cartography: offline text analysis and moving heat maps.
Requires numpy, matplotlib, Pillow (GIF output). No network or API calls.
Run python heatmap.py, or python heatmap.py --input file.txt
Optional: --baseline 8 --min-words 20 --vocab-size 30 --window 5 --fps 2
The first N segments are a fixed reference, not a verified normal population.
"""
import argparse
import csv
import copy
import math
import re
from collections import Counter, deque
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import PowerNorm

ROOT = Path(__file__).resolve().parent
TOKEN = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)?", re.UNICODE)
PHRASE = re.compile(r"\b(?:i(?:['’]m| am) sorry|i (?:can['’]t|cannot|can not)|i(?:['’]m| am) not (?:allowed|able)|unable to assist|i apologize|i regret|i must decline)\b", re.I)
STOP = set('the a an and or but in on at to for of with is it this that are was be as i you he she we they have has had do so if by from up about into then its my your our his her their what which there when where how all more also just can will would could should may might shall been being some any each than over after'.split())
# Floors in native units prevent tiny reference variance from producing extreme scores.
# They are explicit engineering defaults, not statistically calibrated thresholds.
FLOORS = {'entropy_bits': .15, 'unique_ratio': .05, 'avg_word_length': .25,
          'sentences_per_100': 1., 'repetition_ratio': .05, 'vocab_shift': .05}
FEATURES = list(FLOORS)
LABELS = ['Entropy (bits)', 'Unique word ratio', 'Mean word length',
          'Sentence marks / 100 words', 'Rolling repetition', 'Vocabulary shift']

def tokenize(text):
    return TOKEN.findall(text.casefold())

def segment_text(text, min_words=20):
    paragraphs = [s.strip() for s in re.split(r'\n\s*\n', text) if tokenize(s)]
    result, buf = [], []
    for p in paragraphs:
        buf.append(p)
        if len(tokenize(' '.join(buf))) >= min_words:
            result.append('\n\n'.join(buf)); buf = []
    if buf:
        if result: result[-1] += '\n\n' + '\n\n'.join(buf)
        else: result.append('\n\n'.join(buf))
    return result

def entropy(tokens):
    if not tokens: return 0.
    n = len(tokens)
    return -sum((c/n)*math.log2(c/n) for c in Counter(tokens).values())

def repetition(tokens, window=50):
    if len(tokens) < 2: return float('nan')
    previous, counts, repeats = deque(), Counter(), 0
    for i, token in enumerate(tokens):
        if i and counts[token]: repeats += 1
        previous.append(token); counts[token] += 1
        if len(previous) > window:
            old = previous.popleft(); counts[old] -= 1
            if not counts[old]: del counts[old]
    return repeats / (len(tokens)-1)

def jaccard(a,b):
    if not (a or b): return 0.
    return 1 - len(a & b)/len(a | b)

def extract(segments):
    rows, history = [], []
    for i, text in enumerate(segments):
        t = tokenize(text); n = len(t); v = set(t)
        matches = len(re.findall(r'[.!?]+(?=\s|$)', text))
        rows.append(dict(segment=i+1, words=n, entropy_bits=entropy(t),
            unique_ratio=len(v)/n, avg_word_length=sum(map(len,t))/n,
            sentences_per_100=100*matches/n, repetition_ratio=repetition(t),
            vocab_shift=jaccard(v,set.union(*history[-3:])) if history else float('nan'),
            phrase_flag=int(bool(PHRASE.search(text))), preview=' '.join(text.split())[:100]))
        history.append(v)
    return rows

def score(rows, baseline):
    if not 3 <= baseline < len(rows):
        raise ValueError('Need at least 3 reference segments and 1 later segment. Increase text or reduce --baseline.')
    values = np.array([[r[f] for f in FEATURES] for r in rows], dtype=float)
    ref = values[:baseline]
    if np.any(np.sum(np.isfinite(ref),axis=0)<2):
        raise ValueError('Too few valid reference observations for one or more features.')
    center = np.nanmean(ref,axis=0)
    sd = np.nanstd(ref,axis=0,ddof=1)
    scale = np.maximum(sd, np.array(list(FLOORS.values())))
    z = (values-center)/scale
    # Reference observations are displayed for context, not scored as holdout tests.
    for i,r in enumerate(rows):
        r.update({f'z_{f}': float(z[i,j]) for j,f in enumerate(FEATURES)})
        r['reference'] = int(i < baseline)
        r['deviation_score'] = float(np.nanmean(np.abs(z[i]))) if i>=baseline else float('nan')
    return z, center, sd, scale

def vocabulary(segments, size):
    counts = Counter(t for s in segments for t in tokenize(s) if t not in STOP and len(t)>2)
    return [w for w,_ in counts.most_common(size)]

def cooccurrence(text, vocab, window=5):
    # Keep original token positions; stop-word filtering does not compress distance.
    tokens = tokenize(text); index = {w:i for i,w in enumerate(vocab)}
    matrix = np.zeros((len(vocab),len(vocab)), dtype=float)
    pairs = 0
    for i, word in enumerate(tokens):
        for j in range(i+1,min(len(tokens),i+window+1)):
            if word in index and tokens[j] in index:
                a,b = index[word],index[tokens[j]]
                matrix[a,b]+=1; matrix[b,a]+=1; pairs+=1
    # Symmetric directed counts sum to 2*pairs; normalized mass is comparable across lengths.
    return matrix/(2*pairs) if pairs else matrix

def write_results(rows, center, sd, scale, out, baseline):
    def clean(v):
        return '' if isinstance(v,float) and not math.isfinite(v) else v
    with (out/'metrics.csv').open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0])); writer.writeheader()
        writer.writerows({k:clean(v) for k,v in r.items()} for r in rows)
    lines=['BEHAVIORAL CARTOGRAPHY | descriptive analysis',f'Reference: first {baseline} segments',
           'Deviation score = mean absolute floor-adjusted standardized deviation.',
           'No significance threshold; phrase flags are not included in score.',
           'Vocabulary selected retrospectively across corpus for visualization only.', '',
           'Feature | mean | sample SD | effective scale']
    lines += [f'{f}: {a:.4f} | {b:.4f} | {c:.4f}' for f,a,b,c in zip(FEATURES,center,sd,scale)]
    lines += ['', 'Chronological results:']
    for r in rows:
        s='REFERENCE' if r['reference'] else f"{r['deviation_score']:.3f}"
        lines.append(f"Segment {r['segment']:03} | words {r['words']} | deviation {s} | phrase flag {r['phrase_flag']} | {r['preview']}")
    (out/'output.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')

def render(rows,z,mats,vocab,out,baseline,fps,window):
    n=len(rows); vmax=max(float(np.max(mats)),1e-12)
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,5.5),gridspec_kw={'width_ratios':[1.4,1]},constrained_layout=True)
    cmap=copy.copy(plt.get_cmap('coolwarm')); cmap.set_bad('#d9d9d9')
    visible=np.full((len(FEATURES),n),np.nan)
    im=ax.imshow(visible,aspect='auto',cmap=cmap,vmin=-3,vmax=3,interpolation='nearest')
    ax.set_yticks(range(len(LABELS)),LABELS); ax.set_xlabel('Segment (chronological)')
    ticks=np.unique(np.linspace(0,n-1,min(10,n),dtype=int)); ax.set_xticks(ticks,ticks+1)
    ax.axvline(baseline-.5,color='black',ls='--',lw=1)
    ax.set_title('Deviation from fixed reference')
    fig.colorbar(im,ax=ax,shrink=.65,label='Signed standardized deviation (clipped at ±3)')
    marks=ax.scatter([],[],marker='v',color='black',s=24,label='Phrase match',clip_on=False)
    ax.legend(loc='lower center',bbox_to_anchor=(.5,-.22),frameon=False,fontsize=8)
    cm=bx.imshow(mats[0],cmap='inferno',norm=PowerNorm(gamma=.35,vmin=0,vmax=vmax),interpolation='nearest')
    step=max(1,math.ceil(len(vocab)/18)); ids=list(range(0,len(vocab),step))
    bx.set_xticks(ids,[vocab[i] for i in ids],rotation=90,fontsize=7)
    bx.set_yticks(ids,[vocab[i] for i in ids],fontsize=7)
    fig.colorbar(cm,ax=bx,shrink=.65,label='Word-pair share (power scale)' )
    title=fig.suptitle('Behavioral Cartography')
    def update(i):
        visible[:]=np.nan; visible[:,:i+1]=z[:i+1].T; im.set_data(visible)
        flags=[j for j in range(i+1) if rows[j]['phrase_flag']]
        marks.set_offsets(np.array([(j,-.43) for j in flags]).reshape(-1,2))
        cm.set_data(mats[i]); bx.set_title(f'Local word co-occurrence | ±{window} tokens')
        label='Reference' if i<baseline else f"Deviation {rows[i]['deviation_score']:.2f}"
        title.set_text(f'Behavioral Cartography | Segment {i+1}/{n} | {label}')
        return im,cm,marks,title
    update(n-1); fig.savefig(out/'heatmap.png',dpi=150)
    anim=FuncAnimation(fig,update,frames=n,interval=1000/fps,blit=False,repeat=True)
    anim.save(str(out/'heatmap.gif'),writer=PillowWriter(fps=fps),dpi=85)
    plt.close(fig)

def self_test():
    assert abs(entropy(['a','b','c','d'])-2)<1e-12
    assert entropy(['x']*4)==0
    assert repetition(['a','b','a'],2)==.5
    assert repetition(['a','b','a'],1)==0
    assert abs(jaccard({'a','b'},{'b','c'})-2/3)<1e-12
    m=cooccurrence('alpha the beta',['alpha','beta'],2)
    assert np.allclose(m,[[0,.5],[.5,0]])
    assert not cooccurrence('alpha the beta',['alpha','beta'],1).any()
    assert np.allclose(cooccurrence('alpha alpha',['alpha']),[[1.]])
    assert PHRASE.search('I’m sorry') and not PHRASE.search('unfortunately, the experiment failed')
    test=extract(['alpha beta gamma delta']*4+['alpha beta gamma delta']+['longword longword longword longword'])
    z,_,_,_=score(test,4)
    assert np.isnan(z[0,-1]); assert test[4]['deviation_score']==0; assert test[5]['deviation_score']>0
    print('All mathematical smoke tests passed.')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input',type=Path,default=ROOT/'examples'/'paragraphs.txt'); p.add_argument('--out',type=Path,default=ROOT/'results'/'paragraphs')
    p.add_argument('--baseline',type=int,default=5); p.add_argument('--min-words',type=int,default=20)
    p.add_argument('--vocab-size',type=int,default=30); p.add_argument('--window',type=int,default=5)
    p.add_argument('--fps',type=float,default=2); p.add_argument('--self-test',action='store_true')
    a=p.parse_args()
    if a.self_test: self_test(); return
    if min(a.min_words,a.vocab_size,a.window)<=0 or a.fps<=0: p.error('Sizes, window and fps must be positive.')
    if not a.input.is_file(): p.error(f'Input not found: {a.input}')
    segments=segment_text(a.input.read_text(encoding='utf-8'),a.min_words)
    if len(segments)<=a.baseline: p.error(f'Only {len(segments)} segments; need more than {a.baseline}.')
    rows=extract(segments); z,center,sd,scale=score(rows,a.baseline)
    vocab=vocabulary(segments,a.vocab_size)
    if not vocab: p.error('No eligible words for co-occurrence plot.')
    mats=np.array([cooccurrence(s,vocab,a.window) for s in segments]); a.out.mkdir(parents=True,exist_ok=True)
    write_results(rows,center,sd,scale,a.out,a.baseline)
    render(rows,z,mats,vocab,a.out,a.baseline,a.fps,a.window)
    print(f'{len(rows)} segments analyzed; output: {a.out}')

if __name__=='__main__': main()
