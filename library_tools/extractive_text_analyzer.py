import sys
import re
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize
import networkx as nx
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity  # pip install scikit-learn
from textstat import textstat
from sklearn.feature_extraction.text import TfidfVectorizer  # For keywords


def clean_text(text):
    return re.sub(r'\s+', ' ', text.strip())

def extractive_summary(text, ratio=0.3):
    sentences = sent_tokenize(text)
    if len(sentences) < 2:
        return text
    
    stop_words = set(stopwords.words('english'))
    vectorizer = TfidfVectorizer(stop_words=stop_words)
    try:
        vec_matrix = vectorizer.fit_transform(sentences)
    except ValueError:
        return ' '.join(sentences[:int(len(sentences)*ratio)])
    
    sim_matrix = cosine_similarity(vec_matrix)
    graph = nx.from_numpy_array(sim_matrix)
    scores = nx.pagerank(graph)
    ranked = sorted(((scores[i], s) for i, s in enumerate(sentences)), reverse=True)
    num = max(1, int(len(sentences) * ratio))
    return ' '.join([s for _, s in ranked[:num]])

def extract_keywords(text, top_n=10):
    vectorizer = TfidfVectorizer(stop_words='english', max_features=100)
    vec = vectorizer.fit_transform([text])
    indices = np.argsort(vec.toarray()[0])[::-1][:top_n]
    return [list(vectorizer.vocabulary_.keys())[list(vectorizer.vocabulary_.values()).index(i)] for i in indices]

def basic_breakdown(text):
    lines = text.splitlines()
    breakdown = []
    for i, line in enumerate(lines, 1):
        line = line.strip()
        if not line:
            continue
        if 'error' in line.lower() or 'exception' in line.lower():
            breakdown.append(f"Line {i}: Potential issue - {line}")
        elif line.startswith('#') or '//' in line:
            breakdown.append(f"Line {i}: Comment or note - {line}")
        else:
            breakdown.append(f"Line {i}: {line[:50]}...")
    return '\n'.join(breakdown)

def infer_causes(text):
    # Simple pattern-based (not AI, so basic)
    if 'null' in text.lower() and 'reference' in text.lower():
        return "Likely null reference error: Something was accessed before initialization."
    elif 'segmentation fault' in text.lower():
        return "Possible memory access issue: Invalid pointer or buffer overflow."
    # Add more patterns as needed
    return "No clear root cause detected; manual review suggested."

if __name__ == '__main__':
    print("\n=== Paste input (code/log/text). Ctrl+Z + Enter to end ===\n")
    input_text = sys.stdin.read().strip()
    
    print("\n=== Synopsis ===\n")
    print(extractive_summary(input_text))
    
    print("\n=== Breakdown ===\n")
    print(basic_breakdown(input_text))
    
    print("\n=== Potential Causes ===\n")
    print(infer_causes(input_text))
    
    print("\n=== Keywords ===\n")
    print(', '.join(extract_keywords(input_text)))
    
    print("\n=== Readability Metrics ===\n")
    print(f"Flesch Reading Ease: {textstat.flesch_reading_ease(input_text)}")
