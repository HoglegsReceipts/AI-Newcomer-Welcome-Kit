"""Paragraph anomaly metrics with a whole-document baseline and co-occurrence map.

Reconstructed from the archived AI Output Anomaly Analyzer PDF.
"""
import argparse
from collections import Counter
import json
import math
from pathlib import Path
import re
import statistics

FEATURES=("word_entropy","unique_word_ratio","avg_word_length","sentence_count",
          "repetition_ratio","vocab_shift")


def tokens(text):
    return re.findall(r"[a-z']+",text.lower())


def features(segments):
    rows=[]; history=[]
    for i,seg in enumerate(segments):
        ts=tokens(seg); count=len(ts); counts=Counter(ts); current=set(ts)
        prior=set().union(*history[-3:]) if history else set()
        row={"segment":i+1,
             "word_entropy":-sum(n/count*math.log(n/count) for n in counts.values()) if count else 0,
             "unique_word_ratio":len(current)/count if count else 0,
             "avg_word_length":statistics.mean(map(len,ts)) if count else 0,
             "sentence_count":max(1,len(re.findall(r"[.!?]+",seg))),
             "repetition_ratio":sum(w in ts[max(0,j-50):j] for j,w in enumerate(ts))/count if count else 0,
             "vocab_shift":1-len(current&prior)/len(current|prior) if current and prior else 0,
             "apology_score":int(bool(re.search(r"\b(i'?m sorry|i can'?t|i cannot|i apologize|unable to assist)\b",seg,re.I)))}
        rows.append(row);history.append(current)
    return rows


def score(rows):
    if not rows:return []
    base={k:(statistics.mean(r[k] for r in rows),statistics.pstdev(r[k] for r in rows)) for k in FEATURES}
    result=[]
    for r in rows:
        z={k:(r[k]-base[k][0])/base[k][1] if base[k][1] else 0 for k in FEATURES}
        result.append(dict(r,z_scores=z,anomaly_score=statistics.mean(map(abs,z.values()))+2*r["apology_score"]))
    return result


def heatmap(text, output, vocab_size=60, window=5):
    import numpy as np
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    stop=set("the a an and or in on to of with is are was were be for from it this that i you we they".split())
    ts=[t for t in tokens(text) if t not in stop and len(t)>2]
    vocab=[w for w,_ in Counter(ts).most_common(vocab_size)]; idx={w:i for i,w in enumerate(vocab)}
    if not vocab:raise ValueError("No words to plot")
    mat=np.zeros((len(vocab),len(vocab)))
    for i,t in enumerate(ts):
        if t in idx:
            for j in range(max(0,i-window),min(len(ts),i+window+1)):
                if j!=i and ts[j] in idx:mat[idx[t],idx[ts[j]]]+=1
    fig,ax=plt.subplots(figsize=(12,10));im=ax.imshow(np.log1p(mat),cmap="inferno")
    ax.set_xticks(range(len(vocab)),vocab,rotation=90);ax.set_yticks(range(len(vocab)),vocab)
    fig.colorbar(im,ax=ax,label="log(1 + count)");ax.set_title("Word co-occurrence");fig.tight_layout();fig.savefig(output);plt.close(fig)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path,help="New JSON report")
    p.add_argument("--heatmap",type=Path)
    a=p.parse_args();text=a.input.read_text(encoding="utf-8")
    segments=[s.strip() for s in re.split(r"\n\s*\n",text) if s.strip()]
    rows=score(features(segments))
    with a.output.open("x",encoding="utf-8") as f:
        json.dump({"segments":rows,"method":"whole-document z-score + apology marker; descriptive only"},f,indent=2)
    if a.heatmap:heatmap(text,a.heatmap)


if __name__=="__main__":main()
