#!/usr/bin/env python3
"""Audit reproductible du dépôt, avec arrêt explicite en cas d'incohérence.

Usage : python scripts/verify_lab6.py
"""
from __future__ import annotations
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from lab6.core import read_csv, by_unique_id  # noqa: E402


def audit(root: Path = ROOT) -> dict:
    compteurs = json.loads((root / "data/processed/compteurs_prisma_provisoires.json").read_text(encoding="utf-8"))
    master = read_csv(root / "data/processed/tableau_maitre_prisma_7041.csv")
    fulltext = read_csv(root / "data/processed/screening_texte_integral_301.csv")
    exclusions = read_csv(root / "data/processed/motifs_exclusion_proposes_16.csv")
    candidates = read_csv(root / "data/source/candidats_pdf_provisoires_1672.csv")
    raw = read_csv(root / "data/source/dataset_deduplique_7041.csv")
    m, t, e, c, r = (by_unique_id(rows, label) for rows, label in [
        (master, "master"), (fulltext, "fulltext"), (exclusions, "exclusions"),
        (candidates, "candidats"), (raw, "deduplique")])
    if compteurs["identifies"] - compteurs["duplicates"] != len(m):
        raise AssertionError("Les comptes LAB 5 ne correspondent pas au master")
    if sum(compteurs[source] for source in ("scopus", "wos", "ieee", "openalex")) != compteurs["identifies"]:
        raise AssertionError("La somme des quatre sources bibliographiques ne correspond pas au total déclaré")
    if set(m) != set(r):
        raise AssertionError("Le master ne couvre pas exactement les 7 041 notices uniques")
    if not set(t).issubset(m):
        raise AssertionError("Un ID de texte intégral est absent du master")
    if not set(e).issubset(t):
        raise AssertionError("Une exclusion n'existe pas dans le screening intégral")
    if not set(t).issubset(c):
        raise AssertionError("Un texte intégral ne correspond pas à un candidat PDF")
    if len(c) != sum(v['Candidat_PDF_provisoire'] == 'Oui' for v in master):
        raise AssertionError("Discordance nombre de candidats PDF")
    decision_counts = Counter(x["Décision_proposée"] for x in fulltext)
    motif_counts = Counter(x["Motif_exclusion_proposé"] for x in fulltext if x["Décision_proposée"] == "Exclure")
    validation_counts = Counter(x["Validation_humaine"] for x in fulltext)
    for id_, row in t.items():
        target = m[id_]
        choice = row['Décision_proposée']
        if choice == 'Inclure':
            if target['Decision_texte_integral'] != 'Inclure' or target['Decision_finale_validee'] != 'Inclure':
                raise AssertionError(f"{id_} inclusion non concordante")
            if row['Validation_humaine'] != 'Confirmée par le chercheur':
                raise AssertionError(f"{id_} inclusion sans validation")
        elif choice == 'Exclure':
            if target['Decision_texte_integral'] != 'Exclure (proposition)' or target['Decision_finale_validee']:
                raise AssertionError(f"{id_} exclusion artificiellement finalisée")
            if row['Validation_humaine'] != 'En attente de confirmation':
                raise AssertionError(f"{id_} exclusion marquée comme validée à tort")
            if id_ not in e or e[id_]['Motif_propose_texte'] != row['Motif_exclusion_proposé']:
                raise AssertionError(f"{id_} code d'exclusion incohérent")
        else:
            raise AssertionError(f"Décision inattendue pour {id_}: {choice}")
    scanned = sum(v['Statut_texte_integral'] == 'Récupéré et évalué' for v in master)
    non_retrieved = sum(v['Statut_texte_integral'] == 'Non récupéré dans le corpus disponible' for v in master)
    title_confirmed = sum(bool(v['Decision_titre_validee'].strip()) for v in master)
    result = {
        'statut': 'PRISMA_PROVISOIRE',
        'notices_identifiees': compteurs['identifies'],
        'doublons_retires': compteurs['duplicates'],
        'notices_uniques': len(m),
        'candidats_pdf_provisoires': len(c),
        'rapports_texte_integral_recuperes_et_examines': scanned,
        'rapports_non_obtenus_dans_corpus': non_retrieved,
        'inclusions_confirmees_par_chercheur': decision_counts.get('Inclure', 0),
        'exclusions_proposees_non_confirmees': decision_counts.get('Exclure', 0),
        'incertains_dans_lot_301': decision_counts.get('Incertain', 0),
        'motifs_exclusion_proposes': dict(sorted(motif_counts.items())),
        'decisions_titre_resume_humaines': title_confirmed,
        'decision_validation': dict(validation_counts),
        'rappel': 'Nombre d\'études DISTINCTES incluses non déterminé ; ne pas assimiler automatiquement 285 rapports à 285 études.'
    }
    if scanned != len(t) or scanned + non_retrieved != len(c):
        raise AssertionError("Le flux PRISMA des candidats ne se réconcilie pas")
    if decision_counts.get('Exclure', 0) != len(e):
        raise AssertionError("Nombre d'exclusions différent de la liste motivée")
    return result


def main():
    stats = audit()
    path = ROOT / "results/audit_reproductible.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding='utf-8')
    print(json.dumps(stats, ensure_ascii=False, indent=2))
    print(f"\nAudit OK -> {path.relative_to(ROOT)}")


if __name__ == '__main__':
    main()
