# LAB 6 — Screening systématique et PRISMA 2020

**SLR : _Blockchain-Enabled Trustworthy Federated Learning for Secure and Privacy-Preserving Collaborative AI_**

![Validation LAB 6](https://img.shields.io/badge/LAB%206-audit%20reproductible-176b47)
![PRISMA](https://img.shields.io/badge/PRISMA%202020-provisoire-f59e0b)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)

> **Note de transparence :** ce dépôt est un livrable technique du LAB 6 avec les résultats réellement enregistrés. Il **n'affirme pas** que le screening scientifique des 7 041 notices ou le diagramme PRISMA final sont validés. Les conclusions et comptes intermédiaires ne doivent pas être présentés comme un résultat de revue systématique publiable.

## 1. Objectifs du laboratoire

1. Charger les références bibliographiques déjà dédupliquées.
2. Définir des critères d'inclusion et d'exclusion explicites (E1–E7).
3. Préparer le screening titres/résumés et conserver les décisions et désaccords.
4. Calculer l'accord simple et le kappa **si deux évaluateurs ont réellement travaillé indépendamment**.
5. Récupérer les PDF disponibles et en extraire le texte avec PyMuPDF (`fitz`).
6. Documenter les décisions sur texte intégral, leurs motifs et leur statut de validation.
7. Consolider les enregistrements par `ID` et préparer le flux PRISMA 2020.
8. Vérifier les livrables par tests et audit de cohérence.

## 2. Résultats observés

| Étape | Effectif | Statut |
|---|---:|---|
| Notices trouvées (Scopus, WoS, IEEE, OpenAlex) | **14 311** | Recensement source |
| Doublons supprimés | **7 270** | LAB 5 |
| Notices uniques | **7 041** | Corpus de départ du LAB 6 |
| Proposition automatique titres/résumés : inclure | **1 668** | **Non validée humainement** |
| Proposition automatique titres/résumés : exclure | **1 823** | **Non validée humainement** |
| Proposition automatique titres/résumés : incertain | **3 550** | **Non résolue** |
| Candidats proposés pour recherche du PDF | **1 672** | 1 668 + 4 dossiers ajoutés provisoirement |
| PDF récupérés et examinés | **301** | Extraction technique réalisée |
| PDF non obtenus dans le corpus disponible | **1 371** | **Pas automatiquement E7** |
| Rapports proposés « Inclure » | **285** | **Confirmés par le chercheur** |
| Rapports proposés « Exclure » | **16** | **Proposés, à confirmer** |
| Cas « Incertain » parmi les 301 propositions | **0** | Ne concerne pas les 7 041 notices |

**Répartition des 16 motifs proposés :** E4 = 4, E5 = 4, E6 = 8. Aucun E7 définitif enregistré. Les 285 sont des **rapports** et non nécessairement 285 **études indépendantes**.

### Diagramme PRISMA provisoire

![Diagramme PRISMA — provisoire](results/diagramme_prisma_PROVISOIRE.png)

Version [SVG](results/diagramme_prisma_PROVISOIRE.svg). Le diagramme ne doit pas être présenté comme un PRISMA final avant clôture des sélections titres/résumés, de l'accès aux rapports et de la validation des exclusions.

## 3. Installation et vérification rapide

Python 3.10 ou plus récent est recommandé. **L'audit ne nécessite aucune bibliothèque externe.**

```bash
# Exécuter depuis la racine du dépôt
python scripts/verify_lab6.py
python -m unittest discover -s tests -p 'test_*.py' -v
```

Les commandes vérifient les identifiants, la fusion des 301 rapports dans le registre des 7 041 références, le statut des décisions, les codes E4/E5/E6 et le flux des 1 672 candidats. Le rapport JSON est créé dans [`results/audit_reproductible.json`](results/audit_reproductible.json).

**Résultat attendu à partir des fichiers fournis :** 7 041 notices uniques, 1 672 candidats, 301 PDF examinés, 285 inclusions confirmées, 16 exclusions proposées, 1 371 PDF manquants dans le corpus et aucune décision humaine titres/résumés enregistrée.

### Extraire de nouveaux PDF locaux (optionnel)

```bash
python -m pip install -r requirements.txt
python scripts/extract_pdfs.py --pdf-dir "CHEMIN_VERS_VOS_PDFS"
```

Les textes sont écrits dans `local_texts/` (exclu de Git). La commande **ne fabrique aucune décision de screening**. Les PDF et textes extraits sont volontairement absents du dépôt public pour respecter leurs conditions d'accès et de redistribution.

### Accord inter-évaluateurs (si un double screening existe)

```bash
python scripts/accord_evaluateurs.py --input "CHEMIN_VERS_DECISIONS_CONSOLIDEES.csv"
```

Le script attend des colonnes `Décision_A` et `Décision_B`, chacune remplie indépendamment par un évaluateur. Si elles sont vides, il renvoie **non calculable** ; aucun kappa fictif n'est créé.

### Exercice didactique Android sur 10 notices

```bash
python scripts/screening_exemple_simule.py
# Ou avec le VRAI fichier fourni par le formateur :
python scripts/screening_exemple_simule.py --input "CHEMIN/exemple_simule.csv"
```

Le fichier présent dans `data/examples` est un **jeu artificiel de démonstration**, créé pour tester le code (**4 inclusions, 6 exclusions** selon les règles pédagogiques). Ce n'est **pas** le fichier `exemple_simule.csv` du formateur, qui n'était pas disponible. Les règles Android/E1/E2/E3 ne sont PAS celles de la SLR Blockchain–FL.

## 4. Organisation du dépôt

```text
LAB6_GitHub_SLR_Blockchain_FL/
├── README.md
├── requirements.txt
├── .github/workflows/verification.yml   # vérification automatique sur GitHub
├── src/lab6/
│   ├── core.py                             # CSV, unicité, test Android, accord/kappa
│   └── fulltext.py                         # extraction PyMuPDF
├── scripts/
│   ├── verify_lab6.py                      # contrôle complet des effectifs et IDs
│   ├── extract_pdfs.py                     # extraction locale, sans redistribution
│   ├── accord_evaluateurs.py               # accord simple / kappa (si applicable)
│   ├── screening_exemple_simule.py         # exercice pédagogique, séparé du SLR
│   └── historique/                         # scripts de récupération et de screening du TP
├── tests/                                  # tests unitaires ET cohérence sur les vrais CSV
├── data/
│   ├── source/                             # notices dédupliquées + candidats PDF
│   ├── processed/                          # master 7041, screening 301, motifs, audit
│   └── examples/                           # 10 exemples totalement synthétiques
├── results/
│   ├── tableau_maitre_prisma_7041.xlsx
│   ├── screening_texte_integral_301_historique.xlsx
│   ├── diagramme_prisma_PROVISOIRE.png
│   ├── diagramme_prisma_PROVISOIRE.svg
│   └── audit_reproductible.json
└── docs/
    ├── RAPPORT_LAB6.md
    ├── CRITERES_ET_METHODE.md
    ├── GUIDE_EVALUATION_IA.md
    ├── RAPPORT_PRISMA_PROVISOIRE.md
    └── verifications.txt
```

Le fichier historique Excel contient encore la désignation initiale `Décision_humaine_Texte` pour l'ensemble des 301 lignes. **Le registre corrigé de référence est `data/processed/screening_texte_integral_301.csv`**, qui distingue explicitement les **285 inclusions confirmées** des **16 exclusions proposées**. Cette distinction est également conservée dans le tableau maître.

## 5. Matrice de conformité au LAB 6

| Exigence du TP | Preuve dans le dépôt | État |
|---|---|---|
| Dataset dédupliqué | `data/source/dataset_deduplique_7041.csv` | Fait |
| Grille / critères E1–E7 | `docs/CRITERES_ET_METHODE.md` | Documenté |
| Propositions titres/résumés | `data/processed/tableau_maitre_prisma_7041.csv` | Prétri IA ; validation humaine non faite |
| Code PyMuPDF | `src/lab6/fulltext.py`, `scripts/historique/screening_texte_integral.py` | Fait pour 301 PDF locaux |
| Suivi récupération | `data/source/candidats_pdf_provisoires_1672.csv`, `docs/NOTES_RECUPERATION_ORIGINALES.md` | Partiel : 1 371 indisponibles dans le corpus |
| Screening des textes intégraux | `data/processed/screening_texte_integral_301.csv` | 301 propositions classées |
| Justification des exclusions | `data/processed/motifs_exclusion_proposes_16.csv` | Fait, validation des 16 en attente |
| Consolidation du tableau maître | `data/processed/tableau_maitre_prisma_7041.csv` et Excel | Préparée |
| Diagramme PRISMA | `results/diagramme_prisma_PROVISOIRE.png` | **Provisoire** |
| Accord / Kappa | `src/lab6/core.py`, `scripts/accord_evaluateurs.py` | Code testé ; mesure réelle non calculable |
| Vérifications de fin de TP | `docs/verifications.txt`, `tests/` | Fait ; simulation formateur indisponible |

## 6. Limites à ne pas masquer lors de l'évaluation

- Le screening titres/résumés des 7 041 notices comporte des **propositions IA**, et non 7 041 décisions humaines.
- Les **16 exclusions** sont motivées mais leur approbation humaine formelle n'est pas enregistrée.
- Les **1 371 rapports non obtenus** ne sont pas 1 371 exclusions E7 : il manque le suivi de récupération permettant de les qualifier.
- L'assistance IA **n'est pas** un second évaluateur humain indépendant. Le kappa réel n'est donc pas disponible.
- L'unité de PRISMA « étude » peut nécessiter le rapprochement de plusieurs rapports de la même étude.
- Le jeu d'essai de 10 références n'est qu'une démonstration créée pour tester le code.

Pour le détail, voir [Rapport LAB 6](docs/RAPPORT_LAB6.md), [Méthodologie](docs/CRITERES_ET_METHODE.md) et [Guide d'évaluation IA](docs/GUIDE_EVALUATION_IA.md).

## 7. Références

- [PRISMA Statement](https://www.prisma-statement.org/)
- [PyMuPDF](https://pymupdf.readthedocs.io/)
- [pandas](https://pandas.pydata.org/docs/) (utilisé dans les activités initiales, non requis pour les scripts d'audit du dépôt)
- [Rayyan](https://www.rayyan.ai/)
- [Zotero](https://www.zotero.org/)

---

**Périmètre de soumission :** le LAB 6 technique est fourni avec ses preuves et son audit exécutable. **L'analyse SLR complète et la publication d'un PRISMA définitif restent hors du périmètre terminé** à ce stade.
