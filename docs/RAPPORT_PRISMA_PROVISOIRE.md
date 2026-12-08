# LAB 6 — Documentation des motifs et diagramme PRISMA 2020

**Version du 8 décembre 2026 · État provisoire, non publiable comme PRISMA final.**

## Identification

La recherche sur Scopus (3,751), Web of Science (2,416), IEEE Xplore (3,574) et OpenAlex (4,570) a produit **14,311 notices**. La déduplication a éliminé **7,270 doublons**, laissant **7,041 notices uniques**.

## Screening titres et résumés

Pour les 7,041 notices, les propositions automatisées disponibles sont : **1,668 Inclure**, **1,823 Exclure** et **3,550 Incertain**. Le fichier `decisions_consolidees.csv` ne comporte **aucune décision finale humaine** renseignée : il est donc impossible de documenter un nombre définitif de notices exclues sur titre/résumé. Ces propositions IA ne valent pas décisions finales.

## Recherche du texte intégral et éligibilité

Parmi les notices, **1,672** ont été retenues **provisoirement** pour la recherche du texte intégral (1 668 propositions IA « Inclure » et 4 dossiers discutés). **301 PDF** ont été récupérés et examinés ; **1,371 PDF** manquent dans le corpus actuellement disponible. Ces derniers ne doivent pas être tous comptabilisés comme échecs E7 définitifs : des tentatives répétées et documentées sont nécessaires.

Parmi les **301 rapports évalués**, le chercheur a expressément confirmé **285 propositions d'inclusion**. **16 exclusions** sont proposées avec un motif unique et justifié, mais leur confirmation par le chercheur n'est pas encore documentée. Il reste donc **0 « Incertain » dans les propositions de classification des 301 PDF**, sans que le screening global soit achevé.

## Motifs des exclusions proposées après texte intégral

- **E4 — 4 rapports** : absence de lien démontré entre la blockchain et la sécurité/confidentialité/confiance du processus d'apprentissage fédéré (ou intégration inverse).
- **E5 — 4 rapports** : travaux secondaires (survey, review, tutoriel), hors études primaires selon le périmètre retenu.
- **E6 — 8 rapports** : contribution primaire scientifiquement évaluable non démontrée, type documentaire non admissible ou publication rétractée.
- **E1, E2, E3 — 0 proposition d'exclusion sur les 301 textes évalués.**
- **E7 — 0 exclusion confirmée**, car les justificatifs de deux tentatives d'accès échouées ne figurent pas dans le suivi local exploité.

## Définitions opérationnelles E1–E7

| Motif | Définition | Stade applicable |
|---|---|---|
| E1 | Hors période 2020–2027 / non disponible à la date de recherche | Titre/résumé ou texte intégral |
| E2 | Absence de véritable Federated Learning | Titre/résumé ou texte intégral |
| E3 | Absence de blockchain/DLT pertinente | Titre/résumé ou texte intégral |
| E4 | Absence de contribution directe à la sécurité, la confidentialité ou la confiance du processus FL | Texte intégral |
| E5 | Étude secondaire non admissible au corpus primaire : revue, survey, tutoriel | Titre/résumé ou texte intégral |
| E6 | Pas de contribution primaire évaluable / type documentaire non admissible / rétractation | Texte intégral |
| E7 | Texte intégral non récupéré après recherches documentées | **Non-récupération**, et non exclusion après évaluation intégrale |

Ces définitions doivent être conformes au protocole enregistré et appliquées de manière cohérente. Une étude peut être associée à plusieurs rapports bibliographiques ; les **285 rapports retenus ne signifient pas automatiquement 285 études distinctes**.

## Limitations méthodologiques et prochaines tâches

1. Valider ou corriger les 16 exclusions proposées, leur code E4/E5/E6 et leur justification.
2. Finaliser le screening titres/résumés sur les 7 041 notices, notamment les 3 550 cas initialement incertains et les exclusions automatisées.
3. Compléter le suivi de récupération des 1 371 rapports manquants (liens, dates, canaux, tentatives) et vérifier les études multiples.
4. Documenter le fait que la sélection a été assistée par IA, sans deux évaluateurs humains indépendants ni kappa inter-évaluateurs réel.
5. Actualiser le diagramme PRISMA 2020 **après** ces validations. Le diagramme livré maintenant décrit une étape intermédiaire.

Référence : https://equator-network.org/reporting-guidelines/prisma/prisma-flow-diagram.html
