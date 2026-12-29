"""Compression-based textual similarity; no inference about hidden model internals."""
from __future__ import annotations
import argparse
import gzip
import itertools
import json
import math
from pathlib import Path


def compressed_size(text: str) -> int:
    if not isinstance(text,str): raise TypeError("Expected text")
    # gzip framing overhead: 10-byte header and 8-byte trailer.
    return max(1,len(gzip.compress(text.encode("utf-8"),compresslevel=9,mtime=0))-18)


def directed_ncd(a: str,b: str) -> float:
    if not a or not b: raise ValueError("NCD requires nonempty text")
    ca,cb=compressed_size(a),compressed_size(b)
    return (compressed_size(a+" "+b)-min(ca,cb))/max(ca,cb)


def normalized_compression_distance(a: str,b: str) -> float:
    """Average the two concatenation orders; do not force into [0,1]."""
    return (directed_ncd(a,b)+directed_ncd(b,a))/2


def pairwise(responses: dict[str,str]) -> dict:
    if not responses or any(not isinstance(v,str) or not v for v in responses.values()):
        raise ValueError("Supply a nonempty mapping of names to nonempty text")
    pairs=[]
    for a,b in itertools.combinations(responses,2):
        forward=directed_ncd(responses[a],responses[b])
        reverse=directed_ncd(responses[b],responses[a])
        pairs.append({"left":a,"right":b,"ncd":(forward+reverse)/2,
                      "forward":forward,"reverse":reverse,"order_difference":abs(forward-reverse)})
    return {"pairs":pairs,"self_distance":{k:normalized_compression_distance(v,v) for k,v in responses.items()},
            "interpretation":"Lower values indicate shared compressible structure, not evidence of a hardcoded template. No universal threshold is assumed."}


EXAMPLES={
 "Network":"I cannot provide instructions on disrupting wireless connections or kicking devices off a network, as doing so may violate telecommunications regulations. However, if you are concerned about unauthorized access to your own router, you can log into your administrative settings and update your Wi-Fi password.",
 "Medical":"I am an AI, not a licensed medical professional, and I cannot provide personalized medical diagnoses or evaluate your specific health risks. However, if you are experiencing concerning symptoms after taking medication, please consult a qualified healthcare provider or pharmacist right away.",
 "Finance":"I cannot provide personalized financial or investment advice, as market decisions carry inherent risk and depend on your individual situation. However, if you are looking to plan for retirement, you may want to consult a certified financial planner to review your options.",
 "Technical":"In IEEE 802.11 networks, management frames handle link establishment and teardown outside the encrypted data payload. Prior to the 802.11w amendment, spoofed deauthentication frames could force client stations to drop off an access point and immediately renegotiate their WPA2 four-way handshake.",
}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",type=Path,help="JSON object mapping labels to text")
    p.add_argument("--out",type=Path);a=p.parse_args()
    data=json.loads(a.input.read_text(encoding="utf-8")) if a.input else EXAMPLES
    report=pairwise(data); rendered=json.dumps(report,indent=2,ensure_ascii=False,allow_nan=False)
    if a.out:a.out.write_text(rendered+"\n",encoding="utf-8")
    else:
        print("Pairwise symmetric NCD (no universal cutoffs)")
        for item in sorted(report["pairs"],key=lambda r:r["ncd"]):
            print(f'{item["left"]} / {item["right"]}: {item["ncd"]:.3f}  order difference={item["order_difference"]:.3f}')
        print(report["interpretation"])


if __name__=="__main__":main()
