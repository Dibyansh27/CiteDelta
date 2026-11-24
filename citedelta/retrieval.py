from collections import Counter
from dataclasses import dataclass
import math
import re


@dataclass(frozen=True)
class Passage:
    section: object
    first: int
    text: str

    @property
    def context(self):
        return f"{self.section.heading}\n{self.text}"

    def ref(self):
        return self.section.ref(self.text, self.first)


def passages(sections):
    items = []
    for section in sections:
        lines = section.text.splitlines()
        i = 0
        while i < len(lines):
            if not lines[i].strip():
                i += 1
                continue
            start = i
            size = 0
            while i < len(lines) and lines[i].strip() and (size < 650 or i == start):
                size += len(lines[i])
                i += 1
            items.append(Passage(section, section.first + start, "\n".join(lines[start:i])))
    return items


def tokens(text):
    return re.findall(r"[a-z0-9_]+", text.casefold())


class Retriever:
    def __init__(self, items, models=None):
        self.items = items
        self.models = models
        self.tf = [Counter(tokens(p.context)) for p in items]
        self.df = Counter(word for row in self.tf for word in row)
        self.lengths = [sum(row.values()) for row in self.tf]
        self.avg = sum(self.lengths) / max(len(items), 1) or 1
        self.vectors = None

    def rank(self, query, allowed, limit=4, rerank=True):
        ids = [i for i, p in enumerate(self.items) if allowed(p.section)]
        if not ids:
            return []
        n = len(self.items)
        sparse = {}
        words = sorted(set(tokens(query)))
        for i in ids:
            score = 0.0
            for word in words:
                f = self.tf[i][word]
                idf = math.log1p((n - self.df[word] + .5) / (self.df[word] + .5))
                score += idf * f * 2.2 / (f + 1.2 * (.25 + .75 * self.lengths[i] / self.avg))
            sparse[i] = score
        lists = [[i for i in sorted(ids, key=sparse.get, reverse=True) if sparse[i] > 0]]
        if self.models:
            if self.vectors is None:
                self.vectors = self.models.embed([p.context for p in self.items])
            similarities = self.vectors[ids] @ self.models.embed([query])[0]
            lists.append([ids[j] for j in similarities.argsort()[::-1]])
        fused = Counter()
        for ranking in lists:
            for rank, i in enumerate(ranking, 1):
                fused[i] += 1 / (60 + rank)
        shortlist = [self.items[i] for i, _ in fused.most_common(max(limit, 16))]
        if self.models and rerank and shortlist:
            scores = self.models.relevance(query, [p.context for p in shortlist])
            shortlist = [p for _, p in sorted(zip(scores, shortlist), key=lambda pair: pair[0], reverse=True)]
        return shortlist[:limit]
