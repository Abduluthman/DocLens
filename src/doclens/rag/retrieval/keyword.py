"""Inspectable, in-memory BM25 keyword baseline; no model calls."""
from collections import Counter, defaultdict
import json
import math
from pathlib import Path
import re

RETRIEVER_VERSION = "bm25-v1"


def tokenize(text):
    # Keep snake_case API identifiers; punctuation and case are ignored.
    return re.findall(r"[a-z0-9_]+", text.lower())


class KeywordIndex:
    def __init__(self, passages, k1=1.2, b=0.75):
        if not math.isfinite(k1) or k1 <= 0 or not math.isfinite(b) or not 0 <= b <= 1:
            raise ValueError("Require finite k1 > 0 and 0 <= b <= 1")
        self.k1, self.b = k1, b
        self.passages = list(passages)
        ids = [p["id"] for p in self.passages]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate passage IDs")
        self.postings = defaultdict(dict)
        self.lengths = []
        for i, passage in enumerate(self.passages):
            terms = tokenize(" ".join(passage["headings"]) + " " + passage["text"])
            self.lengths.append(len(terms))
            for term, frequency in Counter(terms).items():
                self.postings[term][i] = frequency
        self.average_length = sum(self.lengths) / len(self.lengths) if self.lengths else 0

    @classmethod
    def from_jsonl(cls, path):
        return cls(json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip())

    def search(self, query, top_k=5):
        if isinstance(top_k, bool) or not isinstance(top_k, int) or top_k < 1:
            raise ValueError("top_k must be a positive integer")
        scores = defaultdict(float)
        count = len(self.passages)
        for term in sorted(set(tokenize(query))):
            postings = self.postings.get(term, {})
            if not postings:
                continue
            idf = math.log(1 + (count - len(postings) + 0.5) / (len(postings) + 0.5))
            for i, frequency in postings.items():
                norm = 1 - self.b + self.b * self.lengths[i] / self.average_length
                scores[i] += idf * frequency * (self.k1 + 1) / (frequency + self.k1 * norm)
        ranked = sorted(scores, key=lambda i: (-scores[i], self.passages[i]["id"]))[:top_k]
        return [{"score": scores[i], "passage": self.passages[i]} for i in ranked]
