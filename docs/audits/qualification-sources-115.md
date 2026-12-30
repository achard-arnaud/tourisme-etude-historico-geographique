# Audit des sources par voyage · 14 décembre 2026

Lecture des fichiers de `4295d765851e820ba86621e02ea9c17d4411a9f0` pour #115 et #107.
Aucun texte externe consulté pendant cet inventaire. Les titres, dates et
limites sont des déclarations du registre. Aucune source n’a changé de tier.

## Mesure et reproduction

```bash
for projet in examples/sri_lanka_pre_1948 examples/sri_lanka_post_1948 examples/lille
do
  python scripts/audit_source_coverage.py --project "$projet" | python -c 'import json,sys; print(json.load(sys.stdin)["summary"])'
done
git grep -inE 'white[- ]?list|allow[- ]?list|liste blanche|domaines scientifiques' -- scripts docs tests templates
```

| Voyage | Registres | Notices | T0 | T1 | T2 | T3 | T4 | T5 | Claims |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sri Lanka avant 1948 | 32 | 217 | 11 | 155 | 44 | 5 | 2 | 0 | 135 |
| Sri Lanka après 1948 | 11 | 118 | 13 | 48 | 49 | 1 | 2 | 5 | 98 |
| Lille | 1 | 23 | 0 | 0 | 22 | 0 | 1 | 0 | 18 |

Les 335 notices sri-lankaises emploient 323 ID distincts, dont 12 communs
aux deux voyages. L’audit applique par ID les 80 surcharges de sources de
`00_method/v3_contract_overrides.json` comme `qa_project.py`. Elles ne modifient
aucun tier. Parmi les 68 rôles spécialisés institutionnels effectifs, 19 sont
associés à un autre tier que T2 (12 T1, 7 T0). C’est un signal de revue. Un
acte peut être primaire pour son texte et une synthèse institutionnelle peut
en décrire les conséquences. Un même domaine ne permet pas de trancher.

Sur 390 liens déclarés par les claims sri-lankais, 262 sont réciproques. Sur
297 liens déclarés par les sources, 35 manquent en sens inverse. L’absence
locale d’un identifiant ne démontre pas son inexistence ailleurs. Les 333
mentions `direct` et deux `index_cache` ne documentent pas l’étendue de lecture.
Aucun registre dédié de domaines scientifiques trouvé dans les chemins
recherchés au SHA indiqué. La liste de `legacy_fragment_bypass.py` limite une
dette de migration. Le sitemap de l’intake Ehelepola délimite une collecte.
Le nombre de domaines dans `qa_project.py` reste un indice d’indépendance.
Aucun de ces trois mécanismes ne confère T1.

## Examen individuel du thé

Les deux registres [avant](../../examples/sri_lanka_pre_1948/05_sources/source_register_run18_tea.json)
et [après](../../examples/sri_lanka_post_1948/05_sources/source_register_run18_tea.json)
contiennent 24 notices pour 19 URL littérales. **Pour chaque ligne**, le tier
indiqué est à la fois l’ancien et l’actuel. Aucune décision de reclassement,
aucun auteur de décision. Une revue devra dater et signer tout changement
avec édition, passage et justification. Les 17 notices T1 autres que les
deux travaux universitaires signalés exigent d’abord de qualifier le genre
du document. Même ces deux travaux nécessitent une lecture localisée.

| ID | Tier conservé | Contrôle à mener avant usage |
| --- | --- | --- |
| SLTB-HISTORY-MATURE | T2 | Distinguer récit sectoriel et trajectoire d’une plantation. |
| SLR-RAILWAY-HISTORY-R18 | T2 | Dater les lignes et rechercher les flux avant d’attribuer une conversion au rail. |
| PARL-ESTATE-LABOUR-1945 | T1 | Isoler l’énoncé administratif et ses catégories coloniales de l’analyse rétrospective. |
| LABOUR-INDIAN-IMMIGRANT-TA | T1 | Identifier article, version tamoule et entrée en vigueur. |
| LABOUR-ESTATE-QUARTERS-TA | T1 | Séparer la norme de logement des conditions observées. |
| LABOUR-INDIAN-IMMIGRANT-SI | T1 | Aligner les versions cinghalaise et tamoule avant toute comparaison. |
| WENZLHUEMER-LABOUR-2007 | T1 | Localiser méthode et passage du travail universitaire sur la migration. |
| MEYER-HIGHLAND-1992-R18 | T1 | Vérifier le passage du travail universitaire et le doublon possible avec MEYER-HIGHLAND-APPROPRIATION-1992. |
| SLTB-SMALLHOLDER-75 | T2 | Dater le numérateur et le dénominateur de la contribution. |
| SLTB-LION-MARK | T2 | Distinguer marque de certification et indication géographique. |
| EU-CEYLON-TEA-PGI-2026 | T1 | Vérifier l’acte publié. Une demande ne démontre pas un enregistrement final. |
| CBSL-TRADE-2024-TEA | T1 | Localiser le tableau des exportations avant toute analyse de marge. |
| TRI-REPLANTING-GUIDELINE | T2 | Une recommandation technique renseigne-t-elle une décision d’investissement ? |
| CBSL-AER-2022-TEA | T1 | Séparer statistique publiée et attribution causale en présence de chocs multiples. |
| IMF-SL-2022-FERTILIZER | T1 | Contrôler méthode, période et distinction entre diagnostic externe et intention politique. |
| PARL-TEA-BAN-SI-2023 | T1 | Retrouver la réponse précise en cinghalais et ses unités sur l’index commun. |
| CABINET-WAGE-2026 | T1 | Distinguer décision annoncée, mise en œuvre et revenu effectif. |
| PARL-WAGE-2026 | T1 | Identifier les observations du comité et les données de résultat disponibles. |
| PARL-CITIZENSHIP-SI | T1 | Dater la réponse parlementaire et circonscrire la population dénombrée. |
| LABOUR-MIN-WAGE-TA | T1 | Isoler l’instrument applicable et ses amendements sur le portail multilingue. |
| LABOUR-ALLOWANCE-TA | T1 | Comparer le texte à la mesure discutée par le Parlement, sans inférer son effet. |
| PHDT-AR-2024 | T1 | Examiner le rôle spécialisé déclaré et l’indépendance du bilan annuel. |
| DCS-ESTATE-SECTOR | T1 | Identifier définition, millésime et unité statistique avant comparaison. |
| UNILEVER-EKATERRA-2022 | T1 | Vérifier les pages de cession et distinguer déclaration de société et étude indépendante. |

Deux des 42 associations du thé restent à rapprocher. Le claim
`C-R17-KDY-LAND-001` cite l’autre ID Meyer, avec la même URL, et
`C-R18-WAGE-2026-EFFECT` cite seulement `PARL-WAGE-2026`, malgré la référence
inverse depuis `LABOUR-ALLOWANCE-TA`. Ne pas dédupliquer par URL.

## Lille

Les 18 claims ont chacun un lien réciproque, mais aucun fragment qualifié
fourni à ce contrôle. Un statut `gap` décrit une lacune du dossier fourni,
sans jugement de vérité ni effacement des captures antérieures. Le
[guide inventorié](../../examples/lille/05_sources/inventaire_guide_hospice.md)
signale 1467 et 1468 pour l’incendie. Le [lecteur long](../../examples/lille/09_output/Lille_lecture_candidate.md)
emploie 1468 puis signale la divergence. `C-LIL-001` porte sur la fondation
de 1237. Il ne tranche pas ce désaccord. Obtenir deux passages identifiés et
vérifier l’événement visé avant de rapprocher les formulations dans #100.
