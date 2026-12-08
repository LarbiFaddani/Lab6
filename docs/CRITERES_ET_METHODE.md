# Critères d'éligibilité et déroulement méthodologique — LAB 6

## Sujet réel de la SLR

*Blockchain-Enabled Trustworthy Federated Learning for Secure and Privacy-Preserving Collaborative AI.*

### Inclusion recherchée

1. Texte original pertinent pour le **Federated Learning** (FL).
2. Présence d'une **blockchain** ou d'une technologie DLT ayant un rôle explicite dans l'architecture collaborative.
3. Contribution crédible au **renforcement de la confiance, sécurité, confidentialité, intégrité ou auditabilité du FL** (et pas uniquement d'une base de dossiers médicaux indépendante).
4. Étude primaire avec une contribution scientifiquement évaluable, suivant le protocole retenu : méthode, prototype, simulation, expérimentation, validation formelle ou résultats exploitables selon le type d'étude admis.
5. Période documentaire **2020–2027**, sous réserve d'une mise à disposition réelle avant la date limite de recherche.

Ces critères doivent être appliqués à partir d'une lecture scientifique : un résultat obtenu par recherche lexicale ne démontre pas à lui seul l'éligibilité.

### Motifs d'exclusion E1–E7

| Code | Définition opérationnelle du corpus réel | Remarque |
|---|---|---|
| E1 | Hors période de publication retenue, ou non disponible au moment de la recherche | Ne pas exclure 2027 sur la seule année imprimée si l'article était déjà accessible |
| E2 | Absence de Federated Learning véritable | Ne pas confondre avec un modèle centralisé ou une simple mention de FL |
| E3 | Absence d'intégration Blockchain/DLT pertinente | Évaluer le rôle technique et non le seul titre |
| E4 | Absence de lien pertinent à la confiance/sécurité/confidentialité **du processus FL** | Ex. blockchain sécurisant uniquement les dossiers patients |
| E5 | Étude secondaire non admissible aux études primaires (review, survey, tutoriel) | Peut rester utile pour l'état de l'art |
| E6 | Pas de contribution primaire scientifiquement évaluable, document inadmissible ou étude rétractée | Motiver concrètement ; absence de benchmark ne suffit pas toujours à elle seule |
| E7 | Texte intégral non obtenu après deux recherches documentées | Dans PRISMA, distinguer **non récupéré** de **exclu après évaluation du texte** |

**Attention :** la règle « absence d'Android = E1 » est propre au **QCM / exemple pédagogique**. Elle est sans rapport avec ces critères de recherche.

## Cycle de traitement

1. **Identification** : 14 311 notices de quatre sources bibliographiques.
2. **Déduplication** : 7 270 notices supprimées ; 7 041 uniques.
3. **Prétri titres/résumés** : 1 668 « Inclure », 1 823 « Exclure », 3 550 « Incertain » proposés par automatisation, non validés collectivement.
4. **Recherche provisoire de textes** : 1 672 dossiers candidats (1 668 + 4 ajoutés lors de contrôles).
5. **Récupération** : 301 PDF présents sur le poste utilisateur, extraction PyMuPDF complète ; 1 371 non présents dans le corpus actuel.
6. **Screening texte** : 301 propositions ; 285 inclusions acceptées par le chercheur et 16 exclusions motivées à confirmer.
7. **Consolidation** : `ID` unique et statut de validation à chaque phase.
8. **Reporting** : tableau maître Excel/CSV et diagramme PRISMA **provisoire**.

## Double screening, accord et arbitrage

L'accord simple mesure : `nombre de décisions concordantes / nombre d'articles doublement évalués`.

Le kappa de Cohen, pour deux évaluateurs indépendants : `κ = (Po - Pe) / (1 - Pe)`, où Po est l'accord observé et Pe est la concordance attendue par hasard.

Les données actuellement versionnées ne prouvent **aucun double screening humain indépendant**. Les métriques réelles d'accord et kappa ne doivent donc pas être déclarées. Le script `scripts/accord_evaluateurs.py` effectue correctement le calcul sur un futur fichier de double évaluation. Un troisième évaluateur peut arbitrer les désaccords *après* la phase indépendante, si le protocole le prévoit.

## Sécurité scientifique et limites d'automatisation

Les expressions régulières et mots-clés ne sont qu'une **assistance**. Un mot-clé peut se trouver dans la bibliographie et ne pas correspondre à la méthode propre de l'article ; inversement, des synonymes peuvent manquer. Les critères E4, E5 et E6 nécessitent particulièrement l'examen des méthodes, figures, résultats, citations et annexes. Les allégations de performance sans protocole original identifiable doivent être documentées, sans accusation d'inconduite.

## PRISMA : distinction des unités

- **Records (notices)** : résultats bibliographiques, avant/après déduplication.
- **Reports (rapports)** : publications ou PDF consultés au texte intégral.
- **Studies (études)** : études uniques pouvant donner lieu à plusieurs rapports.

Les 285 inclusions enregistrées portent sur des **rapports**. Leur déduplication en études finales n'a pas été vérifiée.
