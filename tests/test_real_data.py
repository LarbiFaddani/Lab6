import sys
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from verify_lab6 import audit


class CorpusAuditTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stats=audit(ROOT)

    def test_prisma_counts(self):
        s=self.stats
        self.assertEqual(s['notices_identifiees'],14311)
        self.assertEqual(s['doublons_retires'],7270)
        self.assertEqual(s['notices_uniques'],7041)
        self.assertEqual(s['candidats_pdf_provisoires'],1672)
        self.assertEqual(s['rapports_texte_integral_recuperes_et_examines'],301)
        self.assertEqual(s['rapports_non_obtenus_dans_corpus'],1371)

    def test_decisions_are_honestly_classified(self):
        s=self.stats
        self.assertEqual(s['inclusions_confirmees_par_chercheur'],285)
        self.assertEqual(s['exclusions_proposees_non_confirmees'],16)
        self.assertEqual(s['incertains_dans_lot_301'],0)
        self.assertEqual(s['decisions_titre_resume_humaines'],0)
        self.assertEqual(s['motifs_exclusion_proposes'],{'E4':4,'E5':4,'E6':8})


if __name__ == '__main__':
    unittest.main()
