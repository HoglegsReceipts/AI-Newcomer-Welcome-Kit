"""Align reference words with independently transcribed audio (ASR or manual)."""
import argparse
import json
from pathlib import Path
import re


def tokenize(text):
    return re.findall(r"\w+(?:['’]\w+)?", text.casefold(), flags=re.UNICODE)


def align(reference, hypothesis, timestamps=None):
    r, h = tokenize(reference), tokenize(hypothesis)
    if timestamps is not None and len(timestamps) != len(h):
        raise ValueError("Timestamp array must match normalized hypothesis tokens")
    if (len(r)+1)*(len(h)+1) > 2_000_000:
        raise ValueError("Compare shorter segments (alignment matrix limit)")
    d = [[0]*(len(h)+1) for _ in range(len(r)+1)]
    for i in range(len(r)+1): d[i][0] = i
    for j in range(len(h)+1): d[0][j] = j
    for i in range(1,len(r)+1):
        for j in range(1,len(h)+1):
            d[i][j] = min(d[i-1][j]+1, d[i][j-1]+1, d[i-1][j-1]+(r[i-1]!=h[j-1]))
    edits=[]
    i,j=len(r),len(h)
    counts={"equal":0,"substitution":0,"deletion":0,"insertion":0}
    while i or j:
        ri=hi=None
        if i and j and d[i][j]==d[i-1][j-1]+(r[i-1]!=h[j-1]):
            ri,hi=i-1,j-1; op="equal" if r[ri]==h[hi] else "substitution"; i-=1; j-=1
        elif i and d[i][j]==d[i-1][j]+1:
            ri=i-1; op="deletion"; i-=1
        else:
            hi=j-1; op="insertion"; j-=1
        counts[op]+=1
        edit={"op":op,"reference":r[ri] if ri is not None else None,
              "hypothesis":h[hi] if hi is not None else None}
        if timestamps is not None and hi is not None:
            edit["audio_timestamp"]=timestamps[hi]
        edits.append(edit)
    return {"reference_words":len(r),"hypothesis_words":len(h),"counts":counts,
            "word_error_rate":d[-1][-1]/len(r) if r else None,"alignment":edits[::-1]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference",type=Path)
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument("--transcript",type=Path,help="Independent audio transcription text")
    source.add_argument("--audio",type=Path,help="Audio file; optional faster-whisper dependency")
    p.add_argument("--model-path",type=Path,help="Existing local faster-whisper model directory (no model download)")
    a=p.parse_args()
    timestamps=None
    if a.audio:
        if not a.model_path or not a.model_path.is_dir():
            p.error("--audio requires an existing local model directory")
        try:
            from faster_whisper import WhisperModel
        except ImportError:
            p.error("Install faster-whisper for direct audio transcription or provide --transcript")
        model=WhisperModel(str(a.model_path),device="cpu",compute_type="int8",local_files_only=True)
        segments,_=model.transcribe(str(a.audio),word_timestamps=True)
        words=[]; timestamps=[]
        for seg in segments:
            for word in seg.words or []:
                for token in tokenize(word.word):
                    words.append(token); timestamps.append({"start_s":word.start,"end_s":word.end})
        hypothesis=" ".join(words)
    else:
        hypothesis=a.transcript.read_text(encoding="utf-8")
    result=align(a.reference.read_text(encoding="utf-8"),hypothesis,timestamps)
    result["method"]="ASR comparison; differences are not proof of mutation" if a.audio else "independent transcript comparison"
    print(json.dumps(result,indent=2))


if __name__=="__main__":
    main()
