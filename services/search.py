"""Local hybrid retrieval over the catalog's public read API."""
import math
import re
import unicodedata
from collections import Counter
from dataclasses import dataclass
from typing import Any

from services.concepts import dimensions, similarity as concept_similarity, vector as concept_vector

SKU_BONUS_A = .15
SKU_BONUS_B = .25
DEFAULT_SKU_BONUS = SKU_BONUS_A
STOP = set("a an and can for in of the to with x".split())


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"[‐‑‒–—−]", "-", value)
    value = re.sub(r"(?<=\d)\.0+(?!\d)", "", value)
    value = re.sub(r"\bwd[ -]?40\b", "wd40", value)
    return re.sub(r"\s+", " ", value).strip()


def terms(value: str) -> list[str]:
    return [word for word in re.findall(r"[a-z0-9]+(?:\.\d+)?", normalize(value))
            if word not in STOP]


@dataclass(frozen=True)
class Hit:
    row: dict[str, Any]
    similarity: float
    keyword: float
    exact: bool
    both: bool
    score: float
    concepts: float = 0.0


@dataclass(frozen=True)
class SearchResult:
    status: str
    hits: list[Hit]


class HybridSearch:
    def __init__(self, catalog):
        self.rows = [dict(row) for row in catalog.all_products()]
        documents = [terms(f"{row['name']} {row['code']} {row['description']}") for row in self.rows]
        frequency = Counter(word for document in documents for word in set(document))
        self.idf = {word: 1 + math.log((1 + len(documents)) / (1 + count))
                    for word, count in frequency.items()}
        self.vectors = [self.vector(document) for document in documents]
        self.concepts = [concept_vector(*(normalize(row[key]) for key in ("name", "code", "description")))
                         for row in self.rows]

    def vector(self, words):
        values = {word: (1 + math.log(count)) * self.idf[word]
                  for word, count in Counter(words).items() if word in self.idf}
        norm = math.sqrt(sum(value ** 2 for value in values.values()))
        return {word: value / norm for word, value in values.items()} if norm else {}

    def rank(self, query, category=None, *, sku_bonus=DEFAULT_SKU_BONUS, semantic=True):
        query = normalize(query)
        words = set(terms(query))
        if not words:
            return []
        vector = self.vector(words)
        query_concepts = concept_vector(query) if semantic else frozenset()
        sizes = dimensions(words)
        hits = []
        for row, document, concepts in zip(self.rows, self.vectors, self.concepts):
            if category and normalize(row["category"]) != normalize(category):
                continue
            name, sku = normalize(row["name"]), normalize(row["code"])
            exact = query == sku
            phrase = any(re.search(r"(?<!\w)" + re.escape(query) + r"(?!\w)", field)
                         for field in (name, sku))
            coverage = len(words.intersection(terms(name + " " + sku))) / len(words)
            keyword = 1.0 if phrase else .65 * coverage
            similarity = sum(value * document.get(word, 0) for word, value in vector.items())
            concept_score = concept_similarity(query_concepts, concepts)
            if similarity < .10 and not keyword and not concept_score:
                continue
            both = similarity >= .10 and keyword > 0
            score = .45 * similarity + .35 * keyword + sku_bonus * exact + .05 * both
            if semantic and not exact:
                score += .50 * concept_score
                if sizes and (concept_score or keyword):
                    specs = dimensions(terms(name + " " + sku))
                    if specs:
                        score += .10 * len(sizes & specs) / len(sizes)
                        if not (sizes & specs):
                            score -= .10
            hits.append(Hit(row, similarity, keyword, exact, both, score, concept_score))
        return sorted(hits, key=lambda hit: (-hit.score, hit.row["id"]))

    def find(self, query, category=None, *, sku_bonus=DEFAULT_SKU_BONUS, semantic=True):
        hits = self.rank(query, category, sku_bonus=sku_bonus, semantic=semantic)
        if not hits:
            return SearchResult("no_results", [])
        top = hits[0]
        exact_matches = sum(hit.exact for hit in hits)
        runner_up = hits[1].score if len(hits) > 1 else 0
        duplicate_name = any(normalize(hit.row["name"]) == normalize(top.row["name"])
                             for hit in hits[1:])
        if exact_matches == 1:
            winner = next(hit for hit in hits if hit.exact)
            return SearchResult("selected", [winner])
        if not exact_matches and not duplicate_name and (not semantic or (top.similarity >= .10 and top.keyword > 0)) and top.score >= .75 and top.score - runner_up >= .15:
            return SearchResult("selected", [top])
        return SearchResult("needs_clarification", hits[:5])
