"""Sparse concept vectors for industrial catalog language.

Groups connect general product classes, uses and features. They contain neither
catalog IDs nor complete benchmark queries. Each concept is one vector dimension.
"""
import math
import re
from typing import Iterable

CONCEPTS = {
    "head_protection": ("hard hat", "hard hats", "safety helmet", "safety helmets", "construction helmet"),
    "ventilation": ("vented", "vents", "ventilation", "ventilated", "air vents"),
    "hand_protection": ("hand protection", "glove", "gloves", "protective gloves"),
    "disposable": ("disposable", "single use", "nitrile", "examination gloves"),
    "visibility_clothing": ("high visibility", "hi vis", "reflective vest", "worker jacket",
                            "safety vest", "visibility vest", "fluorescent", "reflective tape"),
    "penetrating_oil": ("penetrating lubricant", "penetrating oil", "rust loosener",
                        "rust penetrant", "seized bolts", "wd40", "release stuck fasteners"),
    "aerosol": ("aerosol", "spray", "spray can"),
    "surge_protection": ("surge arrester", "surge protector", "surge protection", "spike arrestor",
                         "voltage spike", "transient overvoltage", "spd"),
    "distribution_panel": ("distribution board", "distribution boards", "switchboard",
                           "breaker panel", "consumer unit"),
    "residual_current": ("elcb", "rccb", "rcd", "residual current", "earth leakage",
                         "ground fault breaker"),
    "expansion_anchor": ("dynabolt", "dyna bolt", "expansion anchor", "anchor bolt",
                         "sleeve anchor", "concrete anchor"),
}

PATTERNS = {
    concept: re.compile(r"\b(?:" + "|".join(re.escape(alias) for alias in aliases) + r")\b")
    for concept, aliases in CONCEPTS.items()
}
FEATURES = {"ventilation", "disposable", "aerosol", "distribution_panel"}


def vector(*fields: str) -> frozenset[str]:
    text = re.sub(r"[-_/]+", " ", " ".join(fields))
    return frozenset(concept for concept, pattern in PATTERNS.items() if pattern.search(text))


def similarity(query: frozenset[str], document: frozenset[str]) -> float:
    if not query or not document:
        return 0.0
    shared = query & document
    if not (shared - FEATURES):
        return 0.0
    return len(shared) / math.sqrt(len(query) * len(document))


def dimensions(words: Iterable[str]) -> frozenset[str]:
    return frozenset(word for word in words if re.fullmatch(r"m\d+|\d+(?:\.\d+)?(?:mm|w|a|v)", word))
