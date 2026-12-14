# Mandat : expliquer l'histoire par l'espace et l'espace par l'histoire

Statut : proposition de cadrage ; les mécanismes cibles et arbitrages ci-dessous ne déclarent pas des fonctionnalités existantes ou une décision d'architecture acceptée. Référence : issue #110.

## Finalité

Permettre une enquête historico-géographique réutilisable pour une ville, région, pays ou voyage, depuis une observation locale ou un corpus. Comprendre comment géographie physique et construite, institutions, ressources, techniques, échanges, conflits, sociétés et représentations s'influencent dans le temps. Montrer les mécanismes de transmission entre échelles, et revenir au cas local. Produire un récit intelligible en mobilité, étayé et ouvert aux alternatives, utilisable aussi comme point de départ de recherches.

## Publics et usages

Le voyageur veut interpréter un lieu rencontré. Le lecteur veut comprendre les trajectoires et les relations ; le chercheur veut poursuivre une question à partir des sources, limites, versions et arbitrages. Un même lieu peut appartenir à plusieurs dossiers sans que deux voyages deviennent automatiquement le même cas.

## Parcours cible

1. Délimiter demande, lieux, périodes, acteurs, audience et niveau de preuve ; recueillir les incertitudes.
2. Mobiliser les HIL comme angles de questionnement et identifier hypothèses, alternatives, contre-exemples, lacunes et limites spatiales et temporelles. Un arbre de questions structure l'exploration, pas une preuve d'exhaustivité.
3. Rechercher des sources et les qualifier selon nature, version, statut, localisation, droits, tier T0–T5 et rôle d'ancrage. Une institution reconnue n'établit pas à elle seule chaque affirmation.
4. Extraire des fragments localisables ; formuler des claims unitaires avec source, périmètre, temps, niveau et statut ; consigner contradictions et données manquantes.
5. Articuler le graphe d'entités et relations sourcées, les HIL, les arcs et les changements d'échelle ; formuler des mécanismes testables et distinguer association, hypothèse et causalité.
6. Comparer plusieurs organisations de récit selon cohérence chronologique, pouvoir explicatif, preuve, lisibilité et limites ; conserver le résultat de comparaison et ses critères, sans présenter une auto-évaluation comme une validation indépendante.
7. Composer récit principal, éventuels détours et retours au tronc ; préserver sources et liens, puis produire un export contrôlable et lisible. Un objet artistique peut éclairer une représentation, pas nécessairement prouver le phénomène représenté.
8. Réexaminer les lacunes et effets d'un changement ; enregistrer ce qui est appris et les pistes suivantes. Aucun résultat automatique ne prétend à l'approbation humaine.

La couverture « 360° » désigne ici une recherche large, structurée et criticable : pas une garantie d'exhaustivité.

## Continuités existantes et limites observées

L'architecture documentée dans [architecture.md](architecture.md) distingue recherche, composition, Markdown canonique et export lecteur. Le README décrit huit HIL et des détours avec cycle de vie, retour au tronc et changement d'échelle explicite. Ces contrats décrits ne démontrent pas, à eux seuls, qu'un run spécifique ou un export a été vérifié.

Le cas Lille a été amorcé via #98 et #99 ; son lecteur long et son canonique restent à relier au niveau des preuves (#100). L'audit ciblé de manifeste est disponible mais la séparation voyage/run demeure incomplète (#102). Des tests ont modifié des corpus suivis (#103). Les constats portent sur les preuves mentionnées, non sur une preuve d'absence universelle.

## Exigences pour plusieurs voyages

- Identifier explicitement voyage, projet, arc, run et tentative ; distinguer nouveau cas, reprise, doublon possible et comparaison. Ne pas fusionner automatiquement des dossiers de même titre.
- Préserver les données de recherche et les sorties promues ; isoler les états d'exécution, journaux et tests. Définir les règles de sources partagées, droits et versionnement avant migration.
- Prévoir inventaire, archive, réouverture et suppression ciblée avec prévisualisation des dépendances et conséquences. Une proposition de suppression n'exécute aucune purge ; une opération irréversible exige une décision explicite.
- Rendre les contrôles reproductibles, fournir empreintes et rapports ; séparer contrôles structurels, revue des preuves, validation éditoriale et décision de publication.
- Protéger les contenus privés : ne transférer des dépôts de référence que les mécanismes autorisés ; ne pas recopier des données personnelles dans un dépôt public.

## Décisions à instruire, pas encore des ADR acceptés

- Identité, data et runs, archive et suppression : #106, en lien avec #102 et #103.
- Sources, provenance et graphe : #107, en lien avec #100.
- Collecte 360°, HIL, ToT, self-consistency et boucle de recherche : #108.
- Canonique, détours et preuve de rendu : #109 et #100.

La revue séquentielle des skills et les harvests précèdent la rédaction et l'arbitrage de ces décisions. Un manifest ou une issue n'établit pas qu'une skill a été exécutée.

## Critères d'évaluation

Un nouveau dossier peut être initialisé sans détruire un voyage existant ; une reprise cible explicitement la bonne identité. Chaque proposition majeure indique son statut, son périmètre, sa provenance et l'alternative pertinente. Un détournement d'échelle apporte un mécanisme et revient au cas initial. Les exports indiquent leur source et les contrôles réellement passés ; les images sont inspectées séparément. Les données, les tests et les cas concurrents restent isolés. Les limites d'accès aux sources et les divergences sont visibles.

## Références de travail

- [README](../README.md) et [architecture](architecture.md) : capacités et contrats déclarés.
- #110 : épopée de cadrage ; #98 : Lille ; #100 : traçabilité du lecteur.
- #102 et #103 : isolation des runs et des tests.
- #106–#109 : décisions à instruire.
