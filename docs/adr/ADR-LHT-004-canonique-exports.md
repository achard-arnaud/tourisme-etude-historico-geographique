# ADR-LHT-004 — Relier canonique, détours et exports par un manifeste

Statut : **proposé** · 13 décembre 2026 · Autorité non documentée · Issue #109, dépendance #100.

## Contexte

Quatre couches sont documentées : recherche, composition, Markdown canonique, export lecteur. Le chemin canonique est résolu via output_state. Le rapport long candidat de Lille et le canonique court ne sont pas encore synchronisés ; l'audit d'URL ne prouve pas l'étayage de chaque affirmation.

## Proposition

Utiliser une entrée canonique explicitement résolue, un snapshot/empreinte des entrées et versions, et un manifeste de rendu. Préserver les marqueurs machine jusqu'aux contrôles de rétention, puis les masquer dans la sortie lecteur. Distinguer une annexe candidate d'un contenu promu ; les side stories conservent placement, lineage, payoff et retour, avec mécanisme pour changement d'échelle. Détecter dérives et sources manquantes avant rendu ; signaler distinctement revue historique, validation éditoriale et QA technique.

## Alternatives et conséquences

Rendus parallèles autonomes : souples, mais forte possibilité de divergence ; canonique obligatoire pour toute sortie : cohérent mais peut bloquer l'exploration ; **canonique contrôlé + aperçu candidat étiqueté** : permet exploration sans promotion silencieuse, à condition d'une interface et d'un statut sans ambiguïté.

## Vérification et réexamen

Injecter un marqueur requis absent, une story candidate, un lien modifié et une empreinte périmée ; vérifier que le moteur bloque ou signale conformément au contrat. Contrôler images et lecture réelle séparément des parseurs ; tester aussi la restauration de la source. Pour Lille, cartographier chaque section du lecteur long vers claims et preuves avant toute convergence. Réexaminer si le traitement ralentit les brouillons ou si l'export omet un contenu promu. Contradiction connue sur return_to pour encadré method à trancher avec validateur, sans supposer la règle choisie. Aucun contrôle ne vaut approbation.

Sources : [architecture](../architecture.md), [SOP](../SOP_SIDE_STORIES.md), #100, #109, #111 et PR #104.
