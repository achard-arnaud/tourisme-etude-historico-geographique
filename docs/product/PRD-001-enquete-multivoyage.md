# PRD-001 — Enquêter et raconter plusieurs territoires

Statut : **proposition pour revue**, version 0.1. Date : 13 décembre 2026. Autorité d'acceptation : non documentée. Périmètre : moteur et parcours d'enquête, données et sorties ; pas de déploiement implicite.

## Vision et problème

Permettre à un voyageur, lecteur ou chercheur de comprendre l'histoire par l'espace et l'espace par l'histoire, depuis un lieu jusqu'aux systèmes régionaux et mondiaux, en revenant au terrain. Les HIL, alternatives, chronologie et changements d'échelle soutiennent une enquête large ; « 360° » ne signifie pas exhaustivité prouvée.

Observation : le mandat et README documentent quatre couches, tandis que Lille conserve un lecteur long distinct du canonique (#100) ; l'initialisation est désormais protégée contre un dossier non vide, mais reprise et isolement restent des sujets #102, #103, #112, #113. Une sortie lisible n'implique pas que sa preuve est tracée.

## Publics et parcours

Voyageur : situer un lieu et comprendre ses liens. Lecteur : suivre une histoire causalement cohérente. Chercheur : retrouver références, objections et limites. Opérateur : créer ou reprendre le bon voyage sans perdre les autres. Ces rôles découlent du mandat, leur fréquence réelle n'a pas été mesurée.

Parcours : identifier cas et intention ; préciser période/périmètres/public ; construire questions et alternatives depuis les HIL ; rechercher et qualifier les sources ; localiser fragments et claims ; lier le graphe ; ordonner arcs et détours ; créer le canonique et le rendu ; vérifier et capitaliser les écarts. Une source inaccessible reste signalée ; une source ou un résultat de recherche ne devient pas automatiquement un fait.

## Exigences observables proposées

- **FR-01** Résoudre création, reprise, ambiguïté et identité manquante avant écriture ; refuser une écriture destructive. Tests : deux voyages proches, reprise du bon, collision et lien symbolique. #112.
- **FR-02** Isoler données persistantes, états de run et tentatives, version du moteur et sorties de test ; reprendre sur identité et version explicites. #102 #103 #113.
- **FR-03** Conserver source/version/droits/locator, tier T0–T5 et rôle, fragments, claims typés avec échelles et dates, alternatives et contradiction ; contrôles structurels distincts de la revue de preuve. #107 #115.
- **FR-04** Conduire une recherche HIL, branches, contre-hypothèses et tests discriminants avec journal et couverture limitée ; une self-consistency qualitative ne vaut pas validation indépendante. #108 #118.
- **FR-05** Résoudre les extrémités, provenance et statut des relations ; revoir les lacunes sans transformer densité en vérité. #116.
- **FR-06** Rendre le canonique identifié explicitement ; conserver lineage, statut des détours, manifeste de rendu, accessibilité et revue de sortie ; bloquer promotion non conforme. #100 #109.
- **FR-07** Préparer inventaire, archive, restauration et plan de suppression par voyage avec dépendances, préservation et sélection explicite ; pas de purge sans action autorisée sur une cible identifiée. #114.
- **FR-08** Produire un checkpoint reprenable : prochaine action, versions, résultats de tests et décisions, sans déclarer une compaction effective. #119.

## Périmètre et incréments

I1 : identité, non-écrasement et isolation de test ; I2 : sources, claims et graphe ; I3 : recherche HIL et récits ; I4 : rendu, archivage et reprise de bout en bout. Dépendances et critères sont à détailler par issue ; aucun calendrier, charge ni garantie d'achèvement n'est inféré. La fusion automatique et la publication d'un contenu historique non relu sont exclues.

## Succès et mesure

Proposer de mesurer sur un jeu de cas séparés : initialisations sans écrasement / tentatives de collision ; reprises ciblant le bon voyage / reprises testées ; affirmations majeures avec source et passage / affirmations majeures échantillonnées ; écarts canonique-export détectés / écarts injectés. Définir jeux de référence, baseline, période, responsabilité et cibles avant de les utiliser comme gates. Une valeur élevée ne prouve pas l'exactitude historique.

## Décisions, risques et relais

Stockage hybride ou dépôt seul, identité cross-run, modèle de partage de source, conditions de purge et profondeur de revue restent à arbitrer dans les ADR proposés. Vérifier conflit coût/portabilité et fiabilité des correspondances par tests indépendants. La découverte d'une information privée dans un dépôt public déclenche arrêt et confinement ; ne jamais recopier les cas privés.

Sources : [mandat](../MANDAT_VISION.md), [architecture](../architecture.md), [politique des sources](../source_policy.md), issues #98, #100, #102–#119. État de ces liens à la rédaction ; pas de résultat de marché, de coût ou de validation humaine inventé.
