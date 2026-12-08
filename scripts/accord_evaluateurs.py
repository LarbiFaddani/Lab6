#!/usr/bin/env python3
"""Calcul seulement sur deux évaluations indépendantes réellement renseignées."""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab6.core import read_csv, agreement  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--input', type=Path, required=True)
    ap.add_argument('--col-a', default='Décision_A')
    ap.add_argument('--col-b', default='Décision_B')
    args = ap.parse_args()
    rows = read_csv(args.input)
    if rows and (args.col_a not in rows[0] or args.col_b not in rows[0]):
        raise SystemExit(f'Colonnes manquantes: {args.col_a}, {args.col_b}')
    result = agreement([(r.get(args.col_a, ''), r.get(args.col_b, '')) for r in rows])
    print(json.dumps(result, ensure_ascii=False, indent=2))
    if result['n_double_evalues'] == 0:
        print('AUCUN double screening indépendant disponible : accord et kappa non calculables.')


if __name__ == '__main__':
    main()
