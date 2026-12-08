# Guide de vérification du dépôt par un évaluateur IA / CI

**But :** indiquer où sont les preuves, et ce qui n'est PAS encore une décision scientifique définitive.

## Contrôle en 3 commandes

Depuis la racine du dépôt :

```bash
python scripts/verify_lab6.py
python -m unittest discover -s tests -p 'test_*.py' -v
python scripts/screening_exemple_simule.py
```

**Première commande :** imprime un JSON avec les effectifs réconciliés et indique `Audit OK`. **Deuxième :** exécute huit tests, sans accès réseau ni API externe. **Troisième :** exécute une démonstration à partir de **10 références synthétiques non officielles** (4 inclure, 6 exclure) ; les nombres de l'exercice original `exemple_simule.csv` restent non déterminés, car ce fichier n'était pas disponible.

## Points vérifiables

| Question de contrôle | Fichier(s) et procédure |
|---|---|
| 14 311 notices et 7 270 doublons ? | `data/processed/compteurs_prisma_provisoires.json`, `docs/RAPPORT_LAB6.md` |
| 7 041 références uniques ? | `data/source/dataset_deduplique_7041.csv`, comparaison des IDs par `verify_lab6.py` |
| 1 672 candidats PDF ? | `data/source/candidats_pdf_provisoires_1672.csv` |
| 301 PDFs indexés après extraction ? | `data/processed/screening_texte_integral_301.csv` et scripts PyMuPDF |
| Les décisions texte intégral sont-elles tracées ? | `data/processed/screening_texte_integral_301.csv` : `Décision_proposée` / `Validation_humaine` |
| Les 16 exclusions ont-elles des motifs ? | `data/processed/motifs_exclusion_proposes_16.csv`, E4/E5/E6 |
| Les propositions IA sont-elles séparées des validations humaines ? | `data/processed/tableau_maitre_prisma_7041.csv`, champs `Decision_finale_validee`, `Validation_texte` |
| Le schéma PRISMA est-il prêt ? | `results/diagramme_prisma_PROVISOIRE.png` : **provisoire** |
| Le kappa a-t-il été calculé sur de vraies décisions A/B ? | **Non** ; `scripts/accord_evaluateurs.py` renvoie non calculable si le double screening manque |
| Le QCM / vérification du lab est-il couvert ? | `docs/verifications.txt` |

## Limites explicites à respecter dans la notation

- **Ne pas noter comme terminé** le screening humain exhaustif des 7 041 références.
- **Ne pas supposer** que les 16 exclusions proposées ont été confirmées par l'étudiant.
- **Ne pas transformer** les 1 371 PDF non obtenus en exclusions E7 formelles.
- **Ne pas déclarer** un accord interévaluateurs ou kappa empirique sans décisions A/B indépendantes.
- **Ne pas assimiler** 285 rapports retenus à 285 études distinctes.
- **Ne pas confondre** le dataset `exemple_simule_DEMONSTRATION.csv` avec le fichier imposé par le formateur `exemple_simule.csv`, absent du corpus transmis.

Ce dépôt est un **livrable traçable et testable**, pas une preuve d'achèvement de la SLR complète.
