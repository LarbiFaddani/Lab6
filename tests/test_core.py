import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from lab6.core import agreement, by_unique_id, example_screening, read_csv


class ScreeningTest(unittest.TestCase):
    def test_tutoriel_android(self):
        self.assertEqual(example_screening('AI evaluation on desktop'), ('Exclure','E1'))
        self.assertEqual(example_screening('Android static form, no algorithms'), ('Exclure','E2'))
        self.assertEqual(example_screening('Android machine learning framework proposal'), ('Exclure','E3'))
        self.assertEqual(example_screening('Android deep learning experimental benchmark'), ('Inclure',''))

    def test_kappa_perfect(self):
        stats = agreement([('Inclure','Inclure'),('Exclure','Exclure')])
        self.assertEqual(stats['n_double_evalues'],2)
        self.assertEqual(stats['accord_simple'], 1.0)
        self.assertEqual(stats['kappa_cohen'],1.0)

    def test_missing_assessors_no_kappa(self):
        stats = agreement([('', ''), ('Inclure','')])
        self.assertEqual(stats['n_double_evalues'],0)
        self.assertIsNone(stats['accord_simple'])
        self.assertIsNone(stats['kappa_cohen'])

    def test_simple_agreement(self):
        pairs=[('Inclure','Inclure')]*9+[('Inclure','Exclure')]
        self.assertEqual(agreement(pairs)['accord_simple'],0.9)

    def test_no_duplicates(self):
        with self.assertRaises(ValueError):
            by_unique_id([{'ID':'A'},{'ID':'A'}], 'demo')

    def test_simulated_10_only(self):
        from collections import Counter
        rows = read_csv(ROOT/'data/examples/exemple_simule_DEMONSTRATION.csv')
        self.assertEqual(len(rows),10)
        outcomes = Counter()
        for r in rows:
            d, motif = example_screening(r['Titre'] + ' ' + r['Résumé'])
            self.assertEqual((d,motif),(r['Décision_attendue'],r['Motif_attendu']))
            outcomes[d]+=1
        self.assertEqual(outcomes['Inclure'],4)
        self.assertEqual(outcomes['Exclure'],6)


if __name__ == '__main__':
    unittest.main()
