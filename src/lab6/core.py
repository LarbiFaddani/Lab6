"""Outils indépendants des PDF, utilisables sans dépendance externe."""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

DECISIONS = {"Inclure", "Exclure", "Incertain"}


def read_csv(path: str | Path) -> list[dict[str, str]]:
    with Path(path).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: str | Path, rows: list[dict], fields: list[str]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        wr.writeheader()
        wr.writerows(rows)


def by_unique_id(rows: list[dict], table: str) -> dict[str, dict]:
    indexed = {}
    for r in rows:
        id_ = (r.get("ID") or "").strip()
        if not id_:
            raise ValueError(f"{table}: identifiant manquant")
        if id_ in indexed:
            raise ValueError(f"{table}: identifiant dupliqué {id_}")
        indexed[id_] = r
    return indexed


def agreement(decision_pairs: list[tuple[str, str]]) -> dict:
    """Accord initial indépendant ; exclut toute paire incomplète.

    Renvoie un Kappa nul uniquement si sa valeur mathématique est effectivement zéro.
    Si pas de double évaluation ou dénominateur nul, renvoie None.
    """
    valid = [(a, b) for a, b in decision_pairs if a in DECISIONS and b in DECISIONS]
    if not valid:
        return {"n_double_evalues": 0, "accords": 0, "accord_simple": None, "kappa_cohen": None}
    n = len(valid)
    observed = sum(a == b for a, b in valid) / n
    count_a = Counter(a for a, _ in valid)
    count_b = Counter(b for _, b in valid)
    expected = sum((count_a[x] / n) * (count_b[x] / n) for x in DECISIONS)
    kappa = None if abs(1 - expected) < 1e-12 else (observed - expected) / (1 - expected)
    return {"n_double_evalues": n, "accords": round(observed * n),
            "accord_simple": observed, "kappa_cohen": kappa}


def example_screening(text: str) -> tuple[str, str]:
    """Reproduction EXACTE des règles didactiques Android du sujet.

    Ces règles ne doivent PAS servir à évaluer les articles Blockchain–FL.
    Elles font des erreurs possibles sur les négations et la portée scientifique.
    """
    text = text.lower()
    if "android" not in text:
        return "Exclure", "E1"
    if not any(t in text for t in ["machine learning", "deep learning", "artificial intelligence", "ai"]):
        return "Exclure", "E2"
    if not any(t in text for t in ["experiment", "evaluation", "benchmark", "study"]):
        return "Exclure", "E3"
    return "Inclure", ""
