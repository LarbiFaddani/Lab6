#!/usr/bin/env python3
"""Extraction locale des PDF légitimement accessibles ; aucun PDF n'est redistribué."""
from __future__ import annotations
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab6.core import write_csv  # noqa: E402
from lab6.fulltext import extract_folder  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pdf-dir', type=Path, required=True, help='Dossier local des PDF (non versionné)')
    ap.add_argument('--out-dir', type=Path, default=ROOT / 'local_texts', help='Sortie locale (ignorée par Git)')
    args = ap.parse_args()
    rows = extract_folder(args.pdf_dir, args.out_dir)
    write_csv(args.out_dir / 'index_extraction.csv', rows,
              ['ID','PDF','Pages','Caracteres','Statut','Erreur'])
    print(f"PDF traités: {len(rows)} ; textes extraits: {sum(x['Statut']=='Extrait' for x in rows)}")
    print('Aucune décision d\'inclusion ou d\'exclusion créée automatiquement.')


if __name__ == '__main__':
    main()
