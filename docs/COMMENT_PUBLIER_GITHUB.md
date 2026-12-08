# Publication sur GitHub (Windows PowerShell)

1. Décompresser l'archive ZIP et ouvrir un terminal **dans le dossier** `LAB6_GitHub_SLR_Blockchain_FL`.
2. Créer sur GitHub un **nouveau dépôt vide**, par exemple `LAB6-SLR-Blockchain-FL`, sans README initial.
3. Exécuter les commandes suivantes (remplacer l'adresse distante) :

```powershell
python scripts/verify_lab6.py
python -m unittest discover -s tests -p "test_*.py" -v

git init
git add .
git commit -m "LAB 6: screening, traçabilité et PRISMA provisoire"
git branch -M main
git remote add origin "https://github.com/VOTRE_COMPTE/LAB6-SLR-Blockchain-FL.git"
git push -u origin main
```

4. Vérifier dans l'onglet **Actions** de GitHub que le workflow `Validation LAB 6` est vert.
5. Transmettre **l'URL du dépôt** à la plateforme d'évaluation du lab.

## Protection des contenus

Le dépôt ne contient ni PDF des éditeurs, ni texte intégral extrait. La redistribution de PDF et de contenus sous droit d'auteur nécessite une vérification préalable des licences. Les sorties de traitement et les métadonnées bibliographiques sont incluses comme preuves du travail. Ne jamais publier de clés API, fichiers `.env`, ou documents confidentiels.

## Préservation des versions

Le screening `301_historique.xlsx` est conservé comme archive du travail initial. La référence de statut est `data/processed/screening_texte_integral_301.csv`, avec les colonnes distinguant la validation humaine. Modifier les décisions futures dans une copie versionnée, puis relancer l'audit et mettre à jour le diagramme PRISMA.
