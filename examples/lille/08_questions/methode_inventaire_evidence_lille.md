# Inventaire des affirmations et fragments de Lille

L'inventaire machine [`inventaire_exhaustif_evidence_lille.json`](inventaire_exhaustif_evidence_lille.json) est une photographie structurelle : 43 assertions `C-LIL`, 14 récits secondaires (11 candidats et trois promus), trois fragments candidats du dossier HIL Deûle, 55 relations et 147 blocs de texte du récit canonique. Les empreintes des fichiers et des blocs identifient l'état inventorié ; tout changement des sources, du graphe ou du texte rend la photographie partiellement périmée. Elle ne comptabilise pas les seules « assertions atomiques » du texte : un paragraphe peut en contenir plusieurs, et il faut les séparer lors de l'examen.

## Méthode de couverture

1. Examiner chaque claim et chaque proposition factuelle d'un bloc dans son contexte, unité, chronologie et échelle géographique. Distinguer récit, hypothèse, comparaison, attribution et événement.
2. Pour chaque proposition : relever source citée et passage précis, auteur, date de production, type de source, conditions de consultation (texte complet, extrait indexé ou notice seule), assertions effectivement couvertes, réserves et contre-exemples. Prioriser actes, comptes, documents contemporains et éditions critiques ; mentionner lorsque seule une étude secondaire est accessible.
3. Choisir explicitement `étayé_borné`, `reformulé`, `contredit`, `hypothèse_ouverte`, `source_non_consultée` ou `hors_périmètre` en motivant. Confiance A/B, source répertoriée, chemin résolu ou statut `promoted` ne prouvent pas qu'un fait ou lien causal a été validé. Ne jamais convertir un titre ou résumé en preuve intégrale.
4. Rattacher les propositions retenues au claim, au fragment source, à leur relation, à la limite et au paragraphe ; enregistrer les allers-retours entre périodes et dossiers comme comparaisons lorsque le lien direct n'est pas attesté. Conserver les désaccords, les éléments négatifs et la cote des archives non consultées.
5. Réexaminer chaque détour indépendamment, y compris les trois déjà promus : constater si son texte et les claims couvrent les mêmes faits. Un renvoi bibliographique de section ou de paragraphe n'étaye pas automatiquement toutes les phrases.
6. Mettre à jour la photographie après modifications puis vérifier le nombre d'éléments par disposition ; seules les propositions effectivement examinées peuvent être qualifiées de revues. Les objets inaccessibles restent ouverts avec raison, piste et action ciblée.

## Lacunes précises détectées

- La consultation initiale du dossier `deule_1418.json` est explicitement limitée aux premières pages et ses trois fragments sont `context_only` ; elle ne permet pas de décider seule des effets de l'envasement en 1418. Une recherche ultérieure a retrouvé chez Derville, **page 14**, une mention datée de 1418 citant les Archives départementales du Nord B 17624. Cette pièce primaire n'a pas été consultée. Le passage se trouve dans le développement sur la Haute Deûle : ne pas le placer automatiquement en Basse Deûle, ni confondre gêne rapportée et quantification des arrivées et coûts. L'adresse Persée affichée `pageId=T1_13` peut agréger plusieurs pages dans l'index ; préciser page 14 dans la référence.
- Six relations du graphe ont une source mais pas de `claim_ids` : Hospice→Lille, Bourse→Lille, Lille→Pays-Bas, Louis XIV→Lille 1667, événement 1667→Lille et Provinces-Unies→Pays-Bas. Les assertions ont des liens par ailleurs, mais l'absence de claim sur ces arêtes ne peut pas être déclarée résolue par le seul calcul « zéro claim orphelin ».
- Les 11 anciens récits secondaires restent candidats même lorsqu'ils figurent dans l'annexe du texte : notamment celui de la vanne en 1679, à rattacher au passage précis de Derville p. 16 et à distinguer du cas 1418.
- Les références et affirmations listées en fin de récit et les détours anciens portent sur des périodes et échelles différentes : ne pas reporter sur Lille au XVIIe une étude de Tourcoing au XIXe ou une statistique régionale contemporaine.
- Les billets HIL `questions.md`, les documents sous `08_questions`, les huit pages wiki et les sources sont inventoriés comme supports dans le projet ; leurs propositions doivent être prises au cas par cas et ne sont pas automatiquement incluses dans le décompte des 147 blocs du texte. La liste de fichiers candidats est fournie dans la photographie JSON.

Cette photographie est un plan de travail et n'atteste aucune vérification exhaustive par une personne ou une machine.

## Régénération

Depuis la racine du dépôt : `python scripts/inventory_lille_evidence.py examples/lille`. La commande écrase uniquement la photographie JSON ; elle n’ajoute ni validation historique ni décision de promotion. Relire les comptes et les empreintes après chaque modification.
