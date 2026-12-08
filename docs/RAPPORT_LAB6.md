# Rapport synthétique — LAB 6

## Problématique et objectif

L'objectif du LAB 6 est d'opérationnaliser la sélection systématique de publications primaires sur l'intégration de la blockchain au Federated Learning pour la confiance et la sécurité de l'IA collaborative. Le laboratoire couvre l'acquisition des références, les grilles, l'extraction textuelle, la consolidation des décisions, l'accord entre évaluateurs lorsque mesurable et la préparation du reporting PRISMA.

## Matériel et méthodes

- **Sources d'identification** : Scopus (3 751), Web of Science (2 416), IEEE Xplore (3 574), OpenAlex (4 570) = 14 311 notices.
- **Déduplication préalable (LAB 5)** : 7 270 doublons, aboutissant à 7 041 notices uniques.
- **Prétri** : propositions de screening titres/résumés automatisées (1 668 inclure, 1 823 exclure, 3 550 incertain), sans validation humaine finale de toutes les décisions.
- **Recherche des PDF** : 1 672 candidats provisoires ; 301 PDF récupérés ; 1 371 PDF non présents dans le corpus.
- **Extraction PDF** : PyMuPDF `fitz.open()` puis `page.get_text()` sur chaque page. Textes extraits conservés localement et non redistribués publiquement.
- **Screening intégral** : comparaison avec les critères E1–E7, lecture ciblée assistée et traçabilité par `ID`.
- **Tableau maître** : consolidation par `ID` sans transformer des suggestions automatiques en décisions finales.

## Résultats

| Indicateur | Résultat |
|---|---:|
| PDF soumis au screening intégral | 301 |
| Rapports proposés « Inclure », confirmés par le chercheur | 285 |
| Rapports proposés « Exclure », **à confirmer** | 16 |
| Rapports encore sans proposition de classification parmi les 301 | 0 |
| Motifs des 16 exclusions proposées : E4 | 4 |
| Motifs des 16 exclusions proposées : E5 | 4 |
| Motifs des 16 exclusions proposées : E6 | 8 |

Les preuves individuelles sont dans `data/processed/screening_texte_integral_301.csv` et `data/processed/motifs_exclusion_proposes_16.csv`, et le tableau maître est fourni sur 7 041 notices. Les fichiers générés antérieurement portent parfois le terme `FINAL` dans leur nom alors que les décisions titres/résumés et les exclusions n'ont pas toutes été confirmées : le **présent rapport explicite le véritable statut**.

## Qualité et traçabilité

Le script `scripts/verify_lab6.py` contrôle :

- l'unicité des identifiants dans les jeux de données ;
- la relation 7 041 notices → 1 672 candidats → 301 PDF + 1 371 non présents ;
- la concordance de chaque dossier de texte intégral avec le tableau maître ;
- les 285 inclusions enregistrées comme confirmées par le chercheur ;
- les 16 exclusions documentées mais non attribuées à une validation humaine fictive ;
- les motifs E4/E5/E6 et leur cohérence avec la liste motivée.

La suite de tests unitaires contrôle la logique didactique, l'intégrité du corpus et les formules d'accord. Le calcul de Cohen's kappa sur le corpus réel est **non calculable** car aucun double screening indépendant validé n'est enregistré.

## Discussion et limites

Le nombre de textes disponibles limite le stade d'éligibilité. Les 1 371 références dont le texte manque doivent être suivies par canaux et dates de tentative ; elles ne constituent pas automatiquement des exclusions E7. De plus, les 3 550 propositions « Incertain » du prétri initial ne sont pas résolues scientifiquement. Il est donc **impossible de remplir un diagramme PRISMA final sans inventer des décisions**. Enfin, les 285 rapports inclus peuvent renvoyer à moins de 285 études distinctes.

## Conclusion

**La chaîne technique de screening intégral disponible est opérationnelle**, les 301 rapports sont tracés, les motifs proposés sont documentés et un diagramme PRISMA provisoire est disponible. Le reporting de la SLR complète nécessite encore une revue humaine du prétri, une décision sur les 16 exclusions et un audit des 1 371 PDF manquants.

## Prochaines étapes

1. Confirmer individuellement les 16 exclusions et leurs motifs.
2. Finaliser la sélection titres/résumés et traiter les 3 550 propositions incertaines.
3. Compléter le suivi de récupération des 1 371 rapports.
4. Regrouper les rapports rattachés à la même étude.
5. Générer et faire valider le PRISMA définitif.
