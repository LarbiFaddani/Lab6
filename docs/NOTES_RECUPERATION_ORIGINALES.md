# LAB 6 — Recherche des PDF ouverts et screening intégral (1 672 candidats)

## Périmètre et prudence scientifique

Cette archive part de **1 672 références présélectionnées**, dont **1 645 avec DOI** et **27 sans DOI**, extraites de la sélection précédente. Il s'agit de **propositions d'inclusion** du pré-screening, pas de 1 672 validations intégrales.

Les **3 546 références incertaines** non présentes ici doivent être examinées dans une étape distincte ; elles ne sont ni exclues ni perdues.

Le programme ne télécharge **que les URL explicites de PDF en accès ouvert** signalées par OpenAlex et éventuellement Unpaywall. Il ne contourne aucune authentification, aucun paywall, aucun CAPTCHA. Il vérifie la signature du PDF et sa lecture via PyMuPDF.

**Important** : Cette archive a été initialisée et testée sans accès Internet depuis l'environnement de développement. Aucun PDF réel n'a été récupéré, aucune étude n'a été lue intégralement et aucune exclusion E7 n'a été attribuée.

## Structure du dossier

- `selection_1672.csv` : 1 672 ID, titres, DOI et autres métadonnées.
- `selection_1672_suivi.xlsx` : feuille de consultation de la sélection.
- `selection_1672_Zotero.ris` : métadonnées importables dans Zotero.
- `scripts/telecharger_pdfs_oa.py` : recherche OA, téléchargement et journalisation.
- `scripts/screening_texte_integral.py` : extraction PyMuPDF et aide au screening.
- `pdfs/` : les PDF téléchargés sont nommés `ID.pdf`.
- `sorties/suivi_recherche_oa_1672.csv` : suivi persistant du téléchargement.
- `sorties/journal_tentatives_oa.csv` : journal horodaté de toutes les requêtes et tentatives PDF.
- `sorties/DOI_manquants_a_completer.csv` : liste des DOI manquants.
- `sorties/PDF_recuperes.csv` et `sorties/PDF_recherche_manuelle.csv` : produits à la fin de l'exécution réelle.
- `sorties/textes_extraits/ID.txt` : texte extrait quand un PDF réel est trouvé.
- `sorties/screening_texte_integral.csv` : uniquement les PDF effectivement lus par le script d'analyse.
- `tests/` : tests unitaires avec PDF synthétique, jamais pris pour des articles réels.

## Mise en place Windows PowerShell

Décompresser l'archive dans `C:\Users\LarbiFaddani\Downloads\Lab6\LAB6_Recuperation_OA_1672`.

Ouvrir PowerShell dans ce dossier (pas dans `scripts`). Si le `venv` se trouve dans le dossier parent `Lab6`, l'activer :

```powershell
..\venv\Scripts\Activate.ps1
python -m pip install -r .\requirements.txt
```

**Étape A — Test sur 10 références (vérification réseau / droit d'accès).**

```powershell
python .\scripts\telecharger_pdfs_oa.py --limite 10
```

**Étape B — Recherche sur les références restantes.** Les dix premières déjà traitées sont ignorées ; le suivi est conservé. L'argument sans `--limite` traite toutes les notices encore non recherchées.

```powershell
python .\scripts\telecharger_pdfs_oa.py
```

**Option — Recherche complémentaire Unpaywall.** Si vous souhaitez utiliser Unpaywall, vous devez fournir une adresse e-mail valide à son API. Ne pas mettre de mot de passe :

```powershell
python .\scripts\telecharger_pdfs_oa.py --email "votre.adresse@example.org" --reessayer
```

**Option — Clé gratuite OpenAlex**, seulement si l'API indique qu'elle est nécessaire pour votre volume de requêtes :

```powershell
python .\scripts\telecharger_pdfs_oa.py --api-key "VOTRE_CLE_OPENALEX" --reessayer
```

**Étape C — Extraction des textes réellement téléchargés et pré-analyse.**

```powershell
python .\scripts\screening_texte_integral.py
```

Les PDF sont sauvegardés dans `pdfs\WOS-001813.pdf` etc. Le texte brut est sauvegardé dans `sorties\textes_extraits\ID.txt`. Le programme produit `sorties\screening_texte_integral.csv`, qui ne contient une ligne que pour un PDF réellement lu. Les décisions humaines restent vides.

**Étape D — Vérification scientifique.** Dans `screening_texte_integral.csv`, vérifier systématiquement l'article, l'association ID–PDF, l'étude primaire, la façon dont blockchain contribue à la confiance et sécurité du processus FL, la méthodologie et l'évaluation. Consigner `Décision_humaine_Texte`, `Motif_final`, `Justification_humaine`, `Date_validation` dans la grille `sorties/suivi_recuperation_et_screening.csv` pour que les valeurs soient protégées lors des relances. Ne pas exclure automatiquement faute de mots-clés.

## Journaux et reprises

- `sorties/suivi_recherche_oa_1672.csv` : le script écrit après chaque référence et reprend les travaux déjà effectués. Ne pas effacer ce fichier.
- `sorties/journal_tentatives_oa.csv` : date/heure, ID, API ou URL, succès/échec et code HTTP.
- `sorties/PDF_recherche_manuelle.csv` : à utiliser pour l'éditeur, la bibliothèque, les dépôts institutionnels ou une demande aux auteurs.
- `--reessayer` : nouvelle recherche des notices non récupérées ; ne retélécharge pas les PDF déjà présents.
- `--limite 10` : vérification de fonctionnement ; `--limite 0` (défaut) : tous les dossiers restant à traiter.
- Le script ne modifie pas les fichiers CSV initiaux ; il crée des sorties distinctes.

## Règle E7 de ton TP

Une absence de PDF dans OpenAlex/Unpaywall **ne signifie pas** que le texte intégral est inaccessible. Pour E7, enregistrer au moins **deux tentatives réelles** avec **date, canal, résultat**, par exemple : (1) éditeur / plateforme universitaire, (2) dépôt institutionnel, bibliothèque ou contact auteur. Une erreur HTTP ou un lien manquant ne prouve pas à lui seul qu'un PDF est définitivement inaccessible. L'évaluation finale d'E7 reste humaine et les rapports non récupérés sont séparés des rapports lus puis exclus dans PRISMA.

## Si un fichier PDF est un scan ou appartient à un autre article

- Le script vérifie le format PDF et calcule une concordance lexicale approximative avec le titre. **C'est un signal de qualité, pas une preuve d'identité.**
- Pour `texte court / OCR`, consulter visuellement le PDF et envisager l'OCR uniquement si nécessaire.
- Pour `vérifier association titre`, comparer DOI, auteurs et première page. Ne pas attribuer automatiquement l'étude au mauvais ID.
- Les versions auteurs/preprints peuvent différer de la version publiée ; enregistrer le type de version et la provenance lors de la lecture scientifique.

## Validation des scripts

```powershell
python -m unittest discover -s .\tests -v
```

Tests : PDF lisible / faux PDF refusé, sélection des URL vraiment OA, reprise du traitement, journalisation et absence d'E7 automatique.

## Ressources API

- OpenAlex : https://help.openalex.org/api/
- OpenAlex open access : https://help.openalex.org/data/works/open-access/
- Unpaywall API : https://unpaywall.org/api
- PyMuPDF : https://pymupdf.readthedocs.io/en/latest/recipes-text.html
