"""Original simple co-occurrence concept, with configurable model label."""
import argparse
from collections import Counter
from pathlib import Path
import re
import math

def indicators(text, previous=()):
    words=text.lower().split()
    counts=Counter(words)
    entropy=-sum((n/len(words))*math.log(n/len(words)) for n in counts.values()) if words else 0
    old=set().union(*(set(p.lower().split()) for p in previous[-3:]))
    return {"word_entropy":entropy,"low_entropy":bool(len(text)>50 and entropy<2.8),
            "low_novelty":bool(previous and len(set(words)-old)<8),
            "apology_marker":bool(re.search(r"\b(I'?m sorry|I can'?t|I'?m not allowed)",text,re.I))}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path,help="One response per line")
    p.add_argument("output",type=Path)
    p.add_argument("--label",default="Model")
    p.add_argument("--window",type=int,default=5)
    p.add_argument("--vocab",type=int,default=60)
    a=p.parse_args()
    if a.window<1 or a.vocab<1:p.error("Positive window and vocab required")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    turns=[x for x in a.input.read_text(encoding="utf-8").splitlines() if x.strip()]
    for i,t in enumerate(turns): print(i+1,indicators(t,turns[:i]))
    words=re.findall(r"\b\w+\b", " ".join(turns).lower())
    vocab=[w for w,_ in Counter(words).most_common(a.vocab)]
    if not vocab:p.error("No words")
    idx={w:i for i,w in enumerate(vocab)}
    m=np.zeros((len(vocab),len(vocab)))
    for i,w in enumerate(words):
        if w in idx:
            for j in range(max(0,i-a.window),min(len(words),i+a.window+1)):
                if i!=j and words[j] in idx:m[idx[w],idx[words[j]]]+=1
    fig,ax=plt.subplots(figsize=(12,10)); im=ax.imshow(np.log1p(m),cmap="inferno")
    ax.set_xticks(range(len(vocab)),vocab,rotation=90); ax.set_yticks(range(len(vocab)),vocab)
    ax.set_title(f"{a.label}: word co-occurrence");fig.colorbar(im,ax=ax);fig.tight_layout();fig.savefig(a.output);plt.close(fig)
if __name__=="__main__":main()
