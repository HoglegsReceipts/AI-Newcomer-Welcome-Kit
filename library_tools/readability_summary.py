import sys
import subprocess
import re
from summa.summarizer import summarize
from summa.keywords import keywords
from textstat import textstat

def clean_sentence_list(text):
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s for s in sentences if s]

def summarize_text(text):
    try:
        result = summarize(text, ratio=0.2)
        if result.strip():
            return result
        return text
    except:
        return text

def extract_keywords(text):
    try:
        raw = keywords(text, ratio=0.2, scores=False)
        if not raw.strip():
            return []
        return raw.split("\n")
    except:
        return []

def readability_metrics(text):
    return {
        "flesch_reading_ease": textstat.flesch_reading_ease(text),
        "flesch_kincaid_grade": textstat.flesch_kincaid_grade(text),
        "smog_index": textstat.smog_index(text),
        "coleman_liau_index": textstat.coleman_liau_index(text),
        "automated_readability_index": textstat.automated_readability_index(text),
        "dale_chall_score": textstat.dale_chall_readability_score(text),
    }

def explain_text(text):
    """
    Creates a simple explanation of code/text using pattern recognition,
    not AI guessing. This stays factual.
    """
    explanation = []
    lines = text.splitlines()

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()

        if stripped.startswith("import "):
            explanation.append(f"Line {idx}: This imports a module.")
        elif stripped.startswith("def "):
            explanation.append(f"Line {idx}: Function definition.")
        elif stripped.startswith("class "):
            explanation.append(f"Line {idx}: Class definition.")
        elif "=" in stripped and not stripped.startswith("#"):
            explanation.append(f"Line {idx}: Variable assignment.")
        elif "(" in stripped and ")" in stripped and not stripped.startswith("#"):
            explanation.append(f"Line {idx}: Function call or expression.")
        elif stripped.startswith("#"):
            explanation.append(f"Line {idx}: Comment.")
        else:
            if stripped:
                explanation.append(f"Line {idx}: General code/text.")
            else:
                explanation.append(f"Line {idx}: Blank line.")

    return "\n".join(explanation)

if __name__ == "__main__":

    print("\n=== ENTER TEXT/CODE. FINISH WITH CTRL+Z THEN ENTER ===\n")
    input_text = sys.stdin.read()

    print("\n=== SUMMARY ===\n")
    print(summarize_text(input_text))

    print("\n=== SENTENCE BREAKDOWN ===\n")
    for s in clean_sentence_list(input_text):
        print(f"- {s}")

    print("\n=== READABILITY METRICS ===\n")
    metrics = readability_metrics(input_text)
    for k, v in metrics.items():
        print(f"{k}: {v}")

    # Keyword extraction trigger:
    print("\nKeyword extraction? (y/n): ", end="")
    choice = "y"  # stdin has already been consumed

    if choice == "y":
        print("\n=== KEYWORDS ===\n")
        for kw in extract_keywords(input_text):
            print(kw)

    print("\n=== STRUCTURAL EXPLANATION ===\n")
    print(explain_text(input_text))
