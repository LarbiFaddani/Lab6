#!/usr/bin/env python3
"""Exercice pédagogique ANDROID, distinct du vrai screening Blockchain–FL.

Par défaut, un petit dataset synthétique non officiel sert de démonstration.
Pour répondre au véritable défi de l'énoncé, passer son exemple_simule.csv.
"""
from __future__ import annotations
import argparse
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab6.core import example_screening, read_csv, write_csv  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', type=Path, default=ROOT/'data/examples/exemple_simule_DEMONSTRATION.csv')
    ap.add_argument('--output', type=Path, default=ROOT/'results/screening_exemple_DEMONSTRATION.csv')
    args = ap.parse_args()
    rows = read_csv(args.input)
    if not rows:
        raise SystemExit('Fichier vide')
    out = []
    for row in rows:
        id_ = row.get('ID', '')
        if not id_:
            raise ValueError('La colonne ID est obligatoire')
        texte = row.get('Texte') or ' '.join([row.get('Titre', ''), row.get('Résumé', ''), row.get('Resume', '')])
        decision, motif = example_screening(texte)
        out.append({'ID': id_, 'Décision': decision, 'Motif': motif,
                    'Note': 'Règles Android pédagogiques ; jamais une validation humaine'})
    write_csv(args.output, out, ['ID','Décision','Motif','Note'])
    print('Effectifs pédagogiques:', dict(Counter(r['Décision'] for r in out)))
    print('Résultats:', args.output)


if __name__ == '__main__':
    main()
