# Porto, la part du passage

**[Lire l’histoire](recit.md)** · [Du carnet au chapitre](revue.md) · [Sources](notes.md) · [Matrice](matrice.csv) · [Contradictions et limites](lectures.md)

31 décembre 2026 · Édition de lecture parallèle. La [première chronologie](../porto_chronologique/recit.md) et le [manuscrit historique](../report.md) restent disponibles. La question qui organise la nouvelle histoire est simple. Qui fait place à celui qui passe, qui en supporte le coût et qui gagne le droit de rester ?

## Où la chaîne a rompu

Le premier choix éditorial a été de laisser les chapitres de la vidéo définir les sujets indispensables. La demande portait aussi sur les rapprochements nés des visites. Quand le plan a été enrichi, le nombre de rattachements a servi de mesure de réussite. Ce critère laissait disparaître des pans entiers de l’enquête.

On peut le reproduire. Sur [526546d](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/tree/526546d594bcec2544edb03960e792a6e4f6a2b1/examples/portugal_norte), la commande consignée dans [avant.json](avant.json) génère huit dossiers avec 366 fiches et **zéro fragment, zéro question, zéro carnet**. Le lecteur de dossiers cherchait les extraits dans la capture de terrain. Le projet les gardait dans le corpus versionné du registre des sources. Les pistes de la visite étaient dispersées dans des fichiers libres. Le récit antérieur associait bien 214 fragments à 128 paragraphes dans une table parallèle. Ces liens ne prouvent ni leur transmission par le circuit standard ni le rôle qu’ils ont joué lors de l’écriture. Les fichiers ne permettent pas de reconstituer tous les gestes de rédaction antérieurs.

Autre écart observé, les dossiers d’origine ARC-01 à 04 n’avaient pas de fiche ARC.md. Le sommaire ne voyait donc que quatre des huit dossiers et laissait 282 affirmations hors de ses rubriques. Le contrôle des liens du graphe pouvait réussir malgré cette perte. Enfin, la vérification éditoriale générale regardait encore report.md et les audits globaux par défaut portaient sur le Sri Lanka.

| Vérification | Lecture précédente | Reprise |
|---|---|---|
| Compostelle | P016, mention du raid de 997 | [La traversée et le lit](recit.md#A3), la dépense du pèlerin, le prélèvement et le retour des cordonniers à la dernière page |
| Gouvernement villageois | P059, 64 mots autour de Rio de Onor | [Deux bâtons](recit.md#B1), travail collectif, vin, argent, pâturage et réapparition d’une règle |
| Secours et propriété | La Bourse et le tiers-ordre manquent au texte de lecture | [Ration du malade](recit.md#B2), refuge des fondatrices, cloître, douane et concession |
| Empire | Les événements organisent l’enchaînement | [La cargaison](recit.md#C2), les donneurs d’ordre, la coercition et la possibilité de contourner un intermédiaire |
| Fleuve | Une succession d’ouvrages et de conflits | [La remontée](recit.md#D1), le temps du patron, le financement de la ville, le blocus, le siège et l’accès au marché |
| Travail et habitat | La chronologie aboutit au tourisme | [La requête](recit.md#E1), la grève, le geste de saler, les départs, le choix du quartier et les compteurs d’eau |

## Ce qu’on peut vérifier

- **Au départ** · Les trois fils ont été rapprochés à partir des passages accessibles, des photos et des carnets déjà déposés. Ces passages ne constituent pas une transcription intégrale. Le balisage de la route et les cartels renseignent sur la visite et sur le discours exposé. Leur présence ne valide aucune filiation médiévale. Les [18 photographies indexées](../illustrations/PT-R24.json) restent privées. Les cinq schémas sont originaux.
- **Avant rédaction** · Les 216 extraits précédents avaient une médiane de neuf mots. 71 en avaient moins de huit, 170 moins de douze. Une date courte peut suffire pour dater un acte. Pour établir un mécanisme il faut pouvoir nommer l’acteur, le geste et la limite. 89 entrées apportent un extrait repéré, un contexte rédigé et une limite. Sept ancrages anciens sont explicitement remplacés à l’usage. Les extraits hérités n’ont pas tous été revérifiés dans leur édition originale. Les [notices](notes.md) indiquent les lectures limitées à des extraits indexés.
- **Dans le plan** · Les treize dossiers de rédaction retrouvent 305 fragments distincts. Les cinq nouveaux dossiers prennent en charge vingt carnets et quatorze questions. La [table de reprise](../../00_method/reprise.json) fixe les affectations. Les dossiers incluent désormais le texte des carnets comme piste, avec une empreinte et un destinataire. Une question indique un test et une objection. Le [montage](montage.json) désigne le lieu de son insertion et celui du rappel, y compris les renvois vers une partie antérieure.
- **Pendant la reprise** · Première boucle, séparation des enquêtes et travail parallèle par partie. Deuxième boucle, contre-lecture croisée, reprise des clauses, des comptes et des lieux. Dernière boucle, contrôle des raccords et réexamen des pièces sans emploi. Ont ainsi retrouvé une place la langue de part et d’autre du Minho, les draps à Freixo, les types de navires, les Açores pendant la guerre et la durée de conservation en chai. Les [cinq fichiers de partie](parties) conservent les textes, les références et les décisions. L’ordre est éditorial. Les noms des arcs ne le déterminent pas.
- **À la sortie** · 278 fragments mobilisés, 27 mis en réserve avec un motif individuel dans [edition.json](edition.json). Les 150 autres fiches du graphe sans fragment dans ce corpus restent hors du texte. Les 455 fiches ont une décision dans [couverture.json](couverture.json). La [matrice](matrice.csv) associe chaque référence du paragraphe à ses questions de collecte, ses deux piliers, sa source, son assertion, ses rapprochements éventuels et sa limite. Une pièce peut relever de plusieurs pistes. Un pont incident n’établit aucune causalité.
- **Contrôle de densité** · Le partage des mots entre assertions signale encore 113 contributions de moins de 25 mots. Elles sont examinées en [35 lectures de passages](lectures.md). Ce sont souvent des dates, chiffres ou précisions de lieu. Le signal est conservé après lecture. Gonfler les phrases pour le réduire masquerait le problème.

Le [reçu du graphe](../../04_graph/result_r24.json) porte sur 196 nœuds, 902 arêtes et 26 rapprochements enregistrés. Aucun lien structurel non résolu. Ses 537 propositions automatiques restent hors du graphe validé. Les quatorze questions du terrain ont été travaillées dans le récit. Le moteur de revue les enregistre séparément de ses tests exécutables, dont le plan ne contient aucun. Il ne rend pas d’avis historique. Le financement du risque jusqu’en Inde, la part effective de la dépense des pèlerins à Porto et l’origine exacte de chaque cargaison restent ouverts.

## Suivi des écarts

| Ticket | Contrôle ajouté ou limite à lever |
|---|---|
| [#146](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/issues/146) | Séparer citation courte et portée documentée. La suffisance historique demande une lecture. |
| [#147](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/issues/147) | Bloquer un carnet modifié ou orphelin et conserver les pièces photographiées comme observations. |
| [#148](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/issues/148) | Exiger un passage étayé et un rappel ailleurs pour chaque question. La qualité de ce retour reste éditoriale. |
| [#149](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/issues/149) | Identifier la version vérifiée. Le contrôle spécifique porte sur cette édition. La promotion du manuscrit canonique reste distincte. |
| [#150](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/issues/150) | La suite de tests commune reconstruit désormais Porto. Vérifier les autres projets avant de généraliser. |
| [#151](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/issues/151) | Raccorder le registre versionné aux deux modes. Bloquer les pertes et les discordances de sources. |
| [#152](https://github.com/achard-arnaud/tourisme-etude-historico-geographique/issues/152) | Rétablir les rubriques absentes, vérifier la somme des fiches et résoudre les noms de répertoires des piliers. |

## Rejouer depuis la racine du dépôt

```bash
p=examples/portugal_norte
python scripts/audit_workflow.py "$p/00_method/runs/PT-R24.json"
python scripts/audit_workflow.py "$p/00_method/runs/PT-R25.json"
python scripts/qa_project.py "$p"
python scripts/qa_composition_pipeline.py "$p" --check-only
python "$p/00_method/check_r19.py"
python "$p/00_method/check_r23.py"
python "$p/00_method/check_r24.py"
python -m unittest tests.test_porto_recovery
```

La commande sans argument régénère les deux séries de dossiers dans un répertoire temporaire, compare les entrées, recompose le texte et les annexes en mémoire puis vérifie leurs octets. Après modification volontaire des parties, des détours et du montage, utiliser `check_r24.py --write` pour reconstruire les sorties puis relancer le contrôle. Le tirage PDF se refait avec [render_traversees.py](../../00_method/render_traversees.py) et les fontes indiquées dans son aide. Les contrôles rendent la reconstruction reproductible à texte choisi. Une nouvelle rédaction autonome peut faire des choix différents.
