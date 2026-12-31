# Ce qu’un renvoi peut cacher

Contrelecture de la version *Porto, la part du passage* à la révision `f0e2b1a`. Les décisions ci-dessous concernent cette lecture initiale. Elles servent à évaluer les réécritures successives. Elles ne préjugent ni de leur intégration ni du choix définitif des détours.

## Trois urgences de lecture

**Restituer les maillons absents.** [À Goa](../porto_traversees/recit.md#C4-01), le lecteur suit la bataille et le marché des chevaux. Le renvoi F043 promet aussi le transfert de la capitale depuis Cochin en 1530. Cette transformation administrative manque dans le paragraphe. [À Porto](../porto_traversees/recit.md#E2-03), la Constitution de 1933 apparaît sans le plébiscite de F095. [À l’Olival](../porto_traversees/recit.md#D3-08), le lecteur perd dix ans entre la proclamation de Pierre au Brésil et son retour à la tête des libéraux. Ajouter deux dates ne suffirait pas à faire comprendre de quel droit Pierre et Michel prétendent intervenir.

**Relire les objections.** Plusieurs limites sont formulées à l’échelle de la source, puis transportées à tort d’un fragment à l’autre. Pour F143, la réserve sur les monnaies suèves ne dit rien de la date de la conquête de Portucale. Pour F151, la profession du propriétaire romain ne borne pas les fonctions de la douane médiévale. Pour F113, la profession de Viana ne renseigne pas sur l’influence de l’Espagne. Refaire la lecture à l’échelle de chaque usage avant validation.

**Préserver les explications déjà réussies.** Le texte empêche de confondre part des exportations norvégiennes et part des achats portugais (F056). Il revient sur la différence entre le nom inscrit dans un registre d’expédition et celui du bénéficiaire (F111 et F290). Il distingue la permission d’exporter du vin et l’embarquement des fûts (F125 et F126). Ces explications peuvent rester brèves.

## Comment retrouver les pièces

Le [registre R24](../../05_sources/evidence_r24.json) reprend les verbatims des registres R17, R18, R19, R21, R22 et R23. La comparaison par identifiant retrouve successivement 63, 100, 120, 132, 202 et 216 extraits, puis 305. L’identité de ces textes ne garantit pas la justesse de leur interprétation. L’examen porte sur les extraits, les fiches et les passages conservés dans le dépôt. Les liens externes renvoient à des lectures à approfondir.

Sur les 455 assertions de la [couverture](../porto_traversees/couverture.json), 234 entrent dans le récit principal et 44 dans les détours. Les 177 autres se répartissent entre 27 pièces écartées et 150 fiches sans fragment dans ce corpus, dont des questions ouvertes. Aucune des 150 ne doit devenir un fait par simple reprise de sa formulation.

Le [contrôle de couverture](../../../../scripts/evidence_coverage_contract.py) partage le nombre de mots d’un paragraphe à égalité entre ses assertions et signale les parts cumulées inférieures à 25 mots. Les 113 signaux concernent 90 assertions du récit et 23 des détours dans 35 paragraphes distincts. F077, F078, F079 et F212 reparaissent dans deux passages chacun. Le chiffre de 25 sert à retrouver les concentrations. La relecture tranche ensuite sur la qualité de l’explication.

Les identifiants F, C et S portent dans les fichiers le préfixe `PT-`. Chaque entrée ci-dessous relie le fragment, la fiche et sa source. Les liens de paragraphe ciblent l’ancienne édition. Les [repères détaillés](../porto_traversees/matrice.csv) et le [montage](../porto_traversees/edition.json) permettent de refaire le rapprochement.

## Huit vérifications dans le récit entier

1. **Institutions.** Reprendre ensemble la permission de vendre une maison, la licence de sortie du vin et le droit d’attribuer un logement. Pour chaque décision, identifier le requérant, l’autorité et la possibilité de recours. Après 1640, vérifier les Cortes de 1641 chez [Disney, PT-C04](https://www.cambridge.org/core/books/abs/history-of-portugal-and-the-portuguese-empire/restoration-and-reconstruction/164720A5917C192EFEFB3007AC66EF48). Après 1974, contrôler les étapes de la [construction de la démocratie, PT-C71](https://www.parlamento.pt/Parlamento/Paginas/construcao-democracia_1974-1976.aspx).
2. **Géographie.** Comparer le franchissement près de Cale, le bac de Moledo, le ravitaillement pendant le siège et l’attente à la barre en demandant à chaque fois qui supporte le délai. Sur le Tua, documenter d’abord le service ferroviaire et les dénivellations. L’attribution d’une centrale à Guerche en 1914 reste une question sans source associée dans PT-C75. Rechercher la concession, puis une série de production.
3. **Économie.** Du risque maritime aux revenus de la douane, distinguer montant promis, montant perçu et destination finale. Partir de la [charte de 1293, PT-C101](https://museuvirtualdoseguro.pt/cronologia/1293/), puis vérifier le partage des pertes dans le contrat de 1505. À Ségovie, confronter [Sanz Ayán, note 53](https://media.timtul.com/media/web_aehe/_wp-content_uploads_2001_10_sanzayan.pdf) au protocole madrilène 8999, folio 81r. À Chacim, rechercher un inventaire de métiers à soie et les rémunérations avant de conclure à une organisation comparable.
4. **Société.** Suivre le ménage qui perd un droit de pâture, le revenu saisonnier des séchoirs, l’exil et le logement à titre précaire. Comparer les stocks migratoires avec la [figure 2 de l’Insee, PT-C13](https://www.insee.fr/fr/statistiques/8236359) en vérifiant dates, territoires et définition de chaque population.
5. **Religion et culture.** Mettre face à face les deux lits des Palmeiros en 1307, les restrictions de résidence du tiers-ordre et l’aide pendant la peste. À Tolède et Bragança, la question PT-C144 exige un indice de pratique domestique daté et une provenance. Un aménagement muséographique ne suffit pas à lui seul.
6. **Conflits.** Vérifier les compétences apportées par [Pessanha, PT-C103](https://www.cambridge.org/core/books/abs/sea-in-history-the-medieval-world/manuel-pessanha-et-lorganisation-de-la-flotte-portugaise-au-xive-siecle/BD8C29D6A6F99CEDDB4A632F96C3F002) avant de parler de crédit génois. Pour 1918, partir du [corps portugais dans le Nord de la France, PT-C66](https://www.cheminsdememoire.gouv.fr/fr/hommages-aux-soldats-portugais-morts-pendant-la-grande-guerre), puis rechercher un recrutement local. Pour les guerres coloniales, distinguer la chronologie de chaque front et les motifs individuels de départ.
7. **Réseaux.** Reprendre la concurrence de Venise en vérifiant la [dépêche de 1564 sur Djeddah et Le Caire, PT-C130](https://makale.isam.org.tr/server/api/core/bitstreams/5dcc216e-0056-48d2-ae28-276fb03ae481/content#page=10). À Lille, lire [Lottin, PT-C35](https://www.persee.fr/doc/rnord_0035-2624_1984_num_66_261_4023) avant de rapprocher les bannissements de ceux d’Anvers. À Fécamp et au Sri Lanka, les questions PT-C148 et PT-C149 demandent des comptes de campagne, des prix et des coûts comparables.
8. **Historiographie.** Revenir sur chaque changement d’échelle. Une carte du voyage à Ceylan, une offre en bahars, une vente et une recette royale n’ont pas la même valeur de preuve. Traiter de même le cartel de l’IVDP, la charte du Haut-Douro et les bornes déplacées sur le terrain. Rechercher dans les quittances du refuge l’explication de l’écart de 20 005 réis entre le total annoncé et neuf fois 25 555 réis, sans corriger le document par conjecture.

## Les 27 réserves

**Réexaminer** indique un apport possible à la trame ou un contre-exemple important. **Déplacer** propose un autre support. **Écarter** conserve la pièce au registre en précisant la raison.

### Réexaminer · 8

**F014 · C172 · S07 · HIL-07**

PARES date la confirmation du privilège de la Mesta. Pour Ségovie, chercher un mandat d’achat chez Sanz Ayán (PT-C30), puis une lettre de voiture. Seule la seconde permettrait de suivre les ballots.

**F064 · C214 · S182 · HIL-05**

Tester chez Silva l’interprétation du foral comme offre de peuplement. Exposer les avantages proposés à un ménage puis vérifier les limites à la revente (F228). L’évolution du nombre de foyers demande d’autres pièces.

**F067 · C217 · S185 · HIL-01**

Retrouver les attributions de la Junta de 1763 puis les comptes de travaux. F288 permet de distinguer deux affectations de 480 réis. Une date commune ne relie pas encore les deux caisses à la Junta.

**F102 · C252 · S211 · HIL-01**

La langue exigée pour les dépêches d’un conseil sous l’Union ibérique rend concrètes les garanties de Tomar. Retrouver le texte de 1581 et un acte exécuté. Le registre de Dinis répond à une autre question.

**F128 · C278 · S234 · HIL-03**

Réexaminer ce contre-exemple à une ruine uniforme des ports après 1808. Une hausse des départs à Lisbonne peut coexister avec la perte d’une commission. Chercher frais et destinations à périmètre stable.

**F130 · C280 · S236 · HIL-04**

Le déplacement vers la périphérie et le statut précaire de l’occupant (F301) renseignent deux coûts différents du relogement. Reprendre le premier avec un quartier de départ et un quartier d’arrivée documentés.

**F150 · C300 · S248 · HIL-01**

Les conflits récurrents jusqu’en 1406 méritent de sortir de la réserve après retour à la page 64. Identifier une requête, son auteur et l’arbitre sollicité au lieu de prêter un dessein commun à tous les marchands.

**F152 · C302 · S249 · HIL-06**

La nouvelle enceinte offre une explication spatiale à éprouver. Vérifier sur plan si la berge et Miragaia se retrouvent dans le périmètre défendu. Conserver le bail de 1388 comme preuve autonome de la location.

### Déplacer · 5

**F063 · C213 · S181 · HIL-03**

À Fécamp, placer les rances sous la misaine sur une coupe du voilier. Rapprocher ce rangement du retour des doris chargés de poisson (F048) avant de chercher un dispositif équivalent à Ílhavo.

**F086 · C236 · S196 · HIL-06**

Sur une carte de défense de Lisbonne, distinguer la protection de la base par Torres Vedras de la reprise de Porto en 1809. Vérifier la chronologie de la campagne avant de dessiner les flèches.

**F116 · C266 · S223 · HIL-03**

Reporter séparément la ligne du Tua et celle du Douro (F115). Un horaire et des prix de fret permettraient de savoir si rejoindre le rail a changé le marché accessible aux producteurs de l’intérieur.

**F161 · C311 · S257 · HIL-02**

Dater la rue des Flores sur un plan du XVIe siècle. Avant de parler de déplacement des ateliers, retrouver un bail, un métier et une date. L’état présent des façades ne livre pas ces données.

**F180 · C330 · S275 · HIL-02**

Rapprocher sur deux plans le chantier des Aliados et São Bento. Distinguer une première intervention en 1916 de l’avenue déjà constituée. La ressemblance des calendriers ne suffit pas à définir un programme commun.

### Écarter · 14

**F006 · C83 · S77 · HIL-04**

Remplacer par F245. Dix escudos par pied de chou donnent le barème et l’objet du litige. La somme isolée masque ce que coûte le vol et se confond facilement avec l’amende en vin de F243.

**F031 · C185 · S153 · HIL-01**

L’intitulé du foral ne donne aucune assiette de péage. Pour montrer ce que le pouvoir épiscopal prélève, préférer le sou de F121 et la licence de F228. Rechercher la clause intégrale de portage.

**F054 · C206 · S173 · HIL-01**

Le palier canadien de 38 000 tonnes en 2025–2026 peut servir à vérifier une frise. Son insertion entre deux plafonds annuels ne renseigne ni sur les prises effectives ni sur les arrivages au Portugal.

**F059 · C88 · S177 · HIL-05**

Inscrire la fête au patrimoine en 2019 renseigne sur la reconnaissance du rite. Pour en faire une sanction collective, il faudrait un récit situant l’infraction, le groupe qui la dénonce et les effets de la satire.

**F065 · C215 · S183 · HIL-01**

La prépondérance royale reprend le transfert de 1406 attesté par F157. Pour mesurer la marge du conseil après cette date, choisir la latitude que laisse la lettre de 1588 (F125).

**F068 · C218 · S186 · HIL-03**

Utiliser F291 avec la dénonciation médicale pour tester le contraste entre discours et expéditions. Une accusation de nocivité en 1753 ne permet de calculer aucune baisse du prix.

**F069 · C219 · S187 · HIL-03**

La même fondation est mieux datée dans F163. Garder ici le point de vue institutionnel de l’IVDP pour contrôler la différence entre le texte de 1756 et le tracé de 1757.

**F107 · C257 · S216 · HIL-03**

F292 précise la menace des commissionnaires de 1754. La seule existence de la lettre ne révèle pas comment la restriction des commandes transfère le risque au viticulteur.

**F127 · C277 · S233 · HIL-03**

Conserver la fourchette comme estimation à confronter à des comptes de quinta. Sans monnaie, qualité, point de vente et période identiques, impossible de déduire une variation du prix payé au producteur.

**F136 · C286 · S240 · HIL-02**

La compilation de l’itinéraire et la position de Calem sont deux propositions distinctes. F225 nomme le relais. Il reste à départager les emplacements proposés pour le débarcadère.

**F143 · C293 · S243 · HIL-08**

Le constat d’incertitude ne livre aucune date concurrente. Renvoyer à F226 pour confronter la mention de 716 et la reconstruction des opérations de 713–714, en indiquant qui propose chacune.

**F149 · C299 · S246 · HIL-01**

La faculté de vendre à un habitant laisse inconnue l’autorité qui doit consentir. Garder F228 pour la licence de l’évêque ou du meirinho et relire le prix dans le reste de la clause.

**F173 · C323 · S269 · HIL-02**

Le nom du concepteur ne date pas la mise en service des deux tabliers. Préférer F285 pour expliquer pourquoi inauguration et achèvement diffèrent. Si le concepteur compte, revenir au dossier de Willebroeck.

**F186 · C336 · S281 · HIL-02**

Le seul toponyme d’Entre-os-Rios ne documente pas la rupture du pilier. Pour comparer les franchissements, choisir les ponts urbains et réserver cet accident en amont à une enquête sur la surveillance des ouvrages.

## Les 113 contributions signalées

**Vérifier** appelle un contrôle prioritaire du sens ou de l’attribution. **Développer** désigne les mécanismes auxquels rendre de la place. **Préserver** identifie ce que le passage peut transmettre en peu de mots, avec une précision ou une limite si nécessaire.

### Vérifier · 11

**F039 · C192 · S160 · HIL-07** · [C4-01](../porto_traversees/recit.md#C4-01)

L’année 1279 écarte un anachronisme. Retirer cette borne du corps du chapitre si l’hypothèse d’une continuité politique chola n’est jamais formulée. La garder dans la discussion comparative.

**F043 · C196 · S164 · HIL-01** · [C4-01](../porto_traversees/recit.md#C4-01)

Le renvoi figure en C4-01 sans mention du déplacement de la capitale. Vérifier la page 13 de la notice sur Goa puis exposer le transfert depuis Cochin en 1530. La fonction de capitale n’assure pas le monopole des flux.

**F074 · C224 · S192 · HIL-06** · [C2-07](../porto_traversees/recit.md#C2-07)

Replacer la prise en charge castillane dans les étapes de la conquête, île par île. Éviter que l’ordre des phrases fasse de l’accord de 1479 le déclencheur de toutes les opérations.

**F095 · C245 · S205 · HIL-01** · [E2-03](../porto_traversees/recit.md#E2-03)

E2-03 mentionne la Constitution sans le plébiscite attesté. Restaurer la procédure de 1933 et distinguer l’organisation du scrutin de l’adhésion libre de la population.

**F105 · C255 · S214 · HIL-07** · [C2-07](../porto_traversees/recit.md#C2-07)

L’extrait évoque une charte de privilèges sans en décrire la clause. Retrouver la concession de 1466 et les conditions du commerce des captifs avant de préciser le droit accordé aux habitants.

**F113 · C263 · S220 · HIL-01** · [D3-08](../porto_traversees/recit.md#D3-08)

La lecture parlementaire suggère que le précédent constitutionnel espagnol a facilité l’action. La limite du registre concerne la profession de Viana et manque la question du modèle espagnol. Chercher une référence explicite dans une proclamation.

**F120 · C270 · S227 · HIL-07** · [E4-04](../porto_traversees/recit.md#E4-04)

La date d’adhésion est visible dans le verbatim. Pour imputer à des fonds européens un ouvrage de Porto, chercher la convention de financement, le bénéficiaire et la tranche versée.

**F132 · C282 · S237 · HIL-04** · [E2-07](../porto_traversees/recit.md#E2-07)

Vérifier les définitions de la série du musée et de la figure 2 de l’Insee (PT-C13). Portugais par nationalité et immigrés nés au Portugal constituent deux populations statistiques distinctes.

**F151 · C301 · S242 · HIL-01** · [C2-04](../porto_traversees/recit.md#C2-04)

C2-04 nomme la douane et l’atelier monétaire. La limite du registre concerne une villa romaine. Revenir au premier paragraphe de la notice sur le bâtiment médiéval pour établir quand ces fonctions y coexistent.

**F169 · C319 · S265 · HIL-04** · [D3-08](../porto_traversees/recit.md#D3-08)

Le départ des moines est cité. Vérifier la réaffectation hospitalière dans la suite de la notice avant de s’en servir pour montrer ce qu’un siège fait aux bâtiments de l’Olival.

**F213 · C363 · S302 · HIL-06** · [D3-08](../porto_traversees/recit.md#D3-08)

Entre l’empereur du Brésil et le chef de la force libérale manque le conflit de succession. Documenter les droits revendiqués, l’abdication et la régence avant le débarquement de 1832.

### Développer · 42

**F003 · C124 · S136 · HIL-07** · [C3-04](../porto_traversees/recit.md#C3-04)

Ouvrir sur le commanditaire et la recherche d’épices. Réserver la question des capitaux avancés au contrat de 1505. Le saut de huit ans évite d’imputer le même montage au voyage de Gama.

**F010 · C171 · S138 · HIL-03** · [D2-04](../porto_traversees/recit.md#D2-04)

Remettre les lainages en regard du tarif sur le vin (F011). Le pouvoir de concéder un débouché à l’un est la contrepartie recherchée par l’autre. Chercher ensuite les importations de tissus.

**F019 · C174 · S143 · HIL-04** · [C2-06](../porto_traversees/recit.md#C2-06)

Distinguer celui qui engage un navire de celui qui travaille dans le sucre. Le travail servile côtoie celui des colons libres à Madère. Il faut un inventaire de domaine pour restituer leur répartition.

**F021 · C175 · S144 · HIL-07** · [C4-03](../porto_traversees/recit.md#C4-03)

Replacer Bouré sous la puissance des mansas avant d’aborder le littoral. La géographie de l’approvisionnement reste à établir entre telle mine et tel chargement.

**F024 · C178 · S147 · HIL-06** · [C4-03](../porto_traversees/recit.md#C4-03)

Rendre visibles les acteurs qui réduisent et transfèrent les captifs à Massangano. Revenir aux participations dans plusieurs navires (F268) sans inventer une expédition commune.

**F026 · C180 · S148 · HIL-01** · [C4-04](../porto_traversees/recit.md#C4-04)

Situer le prélèvement du quinto à la fonte et reprendre le calcul sur cent unités soumises à la taxe. La part royale et le gain des marchands du Nord ne se déduisent pas l’un de l’autre.

**F029 · C183 · S151 · HIL-03** · [D1-06](../porto_traversees/recit.md#D1-06)

Décrire comment un tracé en 1757 change la catégorie d’un vin. Le déplacement de la limite autour du Piar en 1758 rend la distinction entre charte et opération de terrain intelligible.

**F040 · C193 · S161 · HIL-06** · [C4-01](../porto_traversees/recit.md#C4-01)

Expliquer pourquoi l’allié Timayya compte devant Bijapur. Conserver ouverte l’identité de son mandant et séparer sa participation des offres sur les chevaux.

**F051 · C12 · S170 · HIL-01** · [E3-05](../porto_traversees/recit.md#E3-05)

Replacer la commission de 1934 dans le gouvernement de l’approvisionnement. Pour expliquer comment elle agit sur les achats, relire les articles du décret au-delà de son sommaire.

**F058 · C110 · S99 · HIL-06** · [C2-07](../porto_traversees/recit.md#C2-07)

Dissocier la concurrence castillane entre puissances et l’opposition des populations insulaires. La comparaison avec le Cap-Vert devient alors un contraste sur les conditions de la conquête.

**F062 · C212 · S180 · HIL-07** · [C4-03](../porto_traversees/recit.md#C4-03)

Suivre un échange sur la Costa da Mina, des manilles ou des textiles contre de l’or. Le reçu de cuivre destiné à Lisbonne (F266) n’identifie aucun des objets échangés ici.

**F071 · C221 · S189 · HIL-05** · [A2-07](../porto_traversees/recit.md#A2-07)

Montrer ce que le déplacement du prestige vers Coimbra et Lisbonne peut changer au choix d’une langue écrite. Une corrélation entre foyers culturels et écriture des actes demande encore une démonstration.

**F076 · C226 · S194 · HIL-07** · [C2-07](../porto_traversees/recit.md#C2-07)

Décrire ce que signifie pour les captifs le rassemblement à Ribeira Grande avant le départ forcé. Conserver l’échelle de la ville et rechercher les lieux de destination dans les registres portuaires.

**F077 · C227 · S195 · HIL-06** · [C4-06](../porto_traversees/recit.md#C4-06) et [D3-05](../porto_traversees/recit.md#D3-05)

Introduire l’injonction de fermer les ports avant l’invasion. Revenir au faible nombre d’expéditeurs britanniques de 1808 pour éprouver ce que les registres permettent de constater.

**F079 · C229 · S195 · HIL-06** · [C4-06](../porto_traversees/recit.md#C4-06) et [D3-05](../porto_traversees/recit.md#D3-05)

Rassembler le départ de la cour et la protection navale britannique, aujourd’hui séparés entre C4-06 et D3-05. Expliquer ensuite comment une décision prise au Brésil affecte les commissionnaires au Portugal.

**F081 · C231 · S198 · HIL-06** · [D3-05](../porto_traversees/recit.md#D3-05)

Faire suivre l’ordre de la Junte de Galice du retrait à Porto. Le pouvoir de déplacer des troupes franchit ici la frontière avant la réorganisation du gouvernement local.

**F082 · C232 · S198 · HIL-01** · [D3-05](../porto_traversees/recit.md#D3-05)

Identifier l’évêque comme président de la junte. Revenir à la fin de la seigneurie épiscopale en 1406 pour distinguer l’autorité politique de crise de l’ancien droit seigneurial.

**F089 · C239 · S56 · HIL-01** · [D3-08](../porto_traversees/recit.md#D3-08)

Mettre en scène ce que réclame le mouvement parti de Porto le 24 août. La proclamation F168 fait passer des auteurs de l’action à la question de la représentation.

**F093 · C243 · S203 · HIL-06** · [E2-03](../porto_traversees/recit.md#E2-03)

Faire de la Rua do Heroísmo une adresse où s’exerce la contrainte. Chercher dans les archives de la PIDE une arrestation documentée avant de donner un nom au prisonnier.

**F098 · C248 · S208 · HIL-06** · [E2-07](../porto_traversees/recit.md#E2-07)

Distinguer les trois fronts africains et retrouver leurs dates d’ouverture. La prolongation du service et les réactions familiales doivent être documentées indépendamment de la simple liste des territoires.

**F100 · C250 · S202 · HIL-01** · [E2-03](../porto_traversees/recit.md#E2-03)

Rapprocher la censure de la prison en distinguant deux moyens d’action. Une épreuve de journal mutilée ou une consigne concernant Porto permettrait d’éclairer le fonctionnement quotidien.

**F111 · C261 · S219 · HIL-03** · [D3-07](../porto_traversees/recit.md#D3-07)

Conserver les destinataires inscrits sur les 37 départs vers le Brésil de 1811. Rechercher ensuite les commanditaires. Un prêteur peut rester absent de la colonne des consignataires.

**F112 · C262 · S220 · HIL-01** · [D3-08](../porto_traversees/recit.md#D3-08)

Donner à João Ferreira Viana un rôle précis dans le Sinédrio. Pour relier son activité de commerçant à ses motifs politiques, retrouver une lettre ou une intervention signée.

**F123 · C273 · S230 · HIL-03** · [C2-06](../porto_traversees/recit.md#C2-06)

Montrer ce que fait précisément Ferreira à Porto, armer pour Madère. Le rapprochement avec le sucre livré en Flandre devient une question vérifiable par le nom du navire et le compte du fret.

**F125 · C275 · S232 · HIL-01** · [C2-05](../porto_traversees/recit.md#C2-05)

La fraction des cent pipes laissée à l’appréciation de la ville rend tangible une compétence municipale. Rechercher la délibération locale pour connaître la décision prise.

**F126 · C276 · S232 · HIL-03** · [C2-05](../porto_traversees/recit.md#C2-05)

Mettre en regard le danger d’une sortie supplémentaire et les intérêts des habitants. L’interdiction éclaire ce que le roi veut protéger, sans établir qu’une disette a eu lieu.

**F129 · C279 · S235 · HIL-03** · [E3-02](../porto_traversees/recit.md#E3-02)

Situer les transports par muletiers dans les années 1820. Les deux provenances, Porto et Lisbonne, empêchent de reconstruire en sens inverse le voyage de la morue citée dans la lettre de 1773.

**F131 · C281 · S237 · HIL-04** · [E2-07](../porto_traversees/recit.md#E2-07)

Expliquer comment la régularisation à Hendaye à partir de 1964 modifie les conditions d’entrée. Mettre en regard le départ depuis le Portugal et la décision administrative à l’arrivée.

**F154 · C304 · S251 · HIL-05** · [C1-03](../porto_traversees/recit.md#C1-03)

La procuration confiée à Ananias en 1386 donne un interlocuteur à la communauté. La rapprocher du bail de 1388 pour distinguer le mandat initial du droit obtenu deux ans plus tard.

**F158 · C308 · S254 · HIL-06** · [C2-04](../porto_traversees/recit.md#C2-04)

Rendre à Porto sa part de la mobilisation de 1415. Pour répondre à la question des réquisitions, chercher qui livre les vivres et qui est remboursé.

**F163 · C313 · S259 · HIL-03** · [D1-06](../porto_traversees/recit.md#D1-06)

Énoncer le pouvoir concédé à la Compagnie en septembre 1756 avant d’en mesurer les effets sur les tavernes et les propriétaires. La date de fondation sert de point de départ à deux litiges.

**F164 · C314 · S260 · HIL-04** · [D1-06](../porto_traversees/recit.md#D1-06)

La contestation du 23 février 1757 mérite sa propre scène. Chercher les droits de vente dénoncés par les taverniers et laisser les chiffres d’exécutions en suspens tant que les bilans divergent.

**F168 · C318 · S264 · HIL-01** · [D3-08](../porto_traversees/recit.md#D3-08)

Rendre aux Cortes leur rôle futur dans la proclamation. L’appel à réunir des représentants, le vote et l’entrée en vigueur du texte sont trois moments à distinguer.

**F175 · C325 · S271 · HIL-01** · [E2-02](../porto_traversees/recit.md#E2-02)

L’échec républicain de janvier 1891 et la proclamation de 1910 laissent dix-neuf ans à expliquer. Chercher quels groupes reprennent le mouvement à Porto après les premières poursuites.

**F181 · C331 · S276 · HIL-01** · [E2-02](../porto_traversees/recit.md#E2-02)

En 1919 la prise du gouvernement civil donne une adresse au retour monarchique. Faire sentir combien l’autorité revendiquée sur le Nord reste brève et territorialement disputée.

**F200 · C350 · S292 · HIL-05** · [C1-05](../porto_traversees/recit.md#C1-05)

Réinscrire les cérémonies de 1543 et 1544 sur le terrain loué en 1388. Une même place permet de suivre le changement de statut des personnes sans identifier les familles présentes.

**F202 · C352 · S293 · HIL-07** · [C1-06](../porto_traversees/recit.md#C1-06)

À Tomar, choisir une garantie concrète, telle la monnaie du royaume, et chercher un acte d’application. Le maintien annoncé des institutions doit pouvoir être confronté à une pratique.

**F211 · C361 · S300 · HIL-06** · [C1-06](../porto_traversees/recit.md#C1-06)

L’entrée militaire de 1580 précède les garanties de 1581. Revenir à la crise de succession en distinguant mobilisation de l’armée et reconnaissance du nouveau roi.

**F212 · C362 · S301 · HIL-07** · [C4-06](../porto_traversees/recit.md#C4-06) et [D3-08](../porto_traversees/recit.md#D3-08)

Conserver l’indépendance proclamée en septembre 1822, puis établir sur pièces la reconnaissance diplomatique. Un client pouvait déjà contourner les intermédiaires portugais depuis l’ouverture des ports.

**F215 · C365 · S303 · HIL-07** · [E2-02](../porto_traversees/recit.md#E2-02)

Donner à l’ultimatum de 1890 son enjeu territorial entre Angola et Mozambique. Une carte doit distinguer prétention de continuité et présence administrative effective.

**F269 · C419 · S357 · HIL-06** · [C3-06](../porto_traversees/recit.md#C3-06)

Déplacer la vente de captifs à Lagos en 1444 avant les voyages vers l’Inde. Reprendre ensuite la façon dont les marchands du Nord investissent dans la traite au lieu de laisser l’épisode isolé dans le détour sur le cuivre.

**F277 · C427 · S365 · HIL-02** · [D2-04](../porto_traversees/recit.md#D2-04)

Les premiers achats britanniques autour de Viana rendent incertaine la destination finale de la demande anglaise. Comparer les marchés accessibles aux deux ports avant d’expliquer l’avantage du Douro.

### Préserver · 60

**F004 · C09 · S09 · HIL-07** · [C3-04](../porto_traversees/recit.md#C3-04)

Donner au journal son statut de copie. Cette précaution explique pourquoi le narrateur peut dénombrer les bâtiments sans être identifié avec certitude.

**F017 · C173 · S142 · HIL-03** · [C4-02](../porto_traversees/recit.md#C4-02)

À Galle, les quatre cents bahars sont offerts. Faire revenir la question de la recette à la revente, une fois retranchés les pertes et les coûts. Ne convertir le poids qu’avec un étalon local.

**F018 · C109 · S98 · HIL-01** · [C2-06](../porto_traversees/recit.md#C2-06)

En 1439, l’autorisation porte sur sept îles alors connues. Une courte précision suffit à distinguer le pouvoir de concéder le peuplement de la présence attestée de colons.

**F020 · C113 · S105 · HIL-01** · [C2-07](../porto_traversees/recit.md#C2-07)

L’exception canarienne dans l’accord d’Alcáçovas règle un conflit entre souverains. Revenir aux résistances insulaires de F106 pour montrer ce qu’un traité laisse entier.

**F022 · C176 · S145 · HIL-07** · [C4-03](../porto_traversees/recit.md#C4-03)

Attribuer à Wilks la thèse sur la position des Wangara dans le négoce akan. Distinguer les intermédiaires commerciaux du souverain qui contrôle un gisement dans une autre région.

**F023 · C177 · S146 · HIL-03** · [C4-03](../porto_traversees/recit.md#C4-03)

Signaler que l’espoir déçu à Cambambe concerne l’argent. Éviter d’enchaîner cet échec et la traite comme si le premier suffisait à expliquer la seconde.

**F030 · C184 · S152 · HIL-08** · [A1-03](../porto_traversees/recit.md#A1-03)

Attribuer au guide municipal le rapprochement entre Portus Cale et Portugal. La certitude du nom moderne doit laisser ouverte la localisation antique étudiée par Alarcão.

**F032 · C186 · S154 · HIL-06** · [C2-04](../porto_traversees/recit.md#C2-04)

Conserver la portée du commandement d’Henri, limitée au contingent du Douro. Ce détail rattache l’infant au chantier et évite de lui attribuer toute l’expédition.

**F033 · C187 · S155 · HIL-03** · [C3-04](../porto_traversees/recit.md#C3-04)

Utiliser les 227 charpentiers et 100 calfats comme image de la division du travail à Lisbonne. Un état de Porto de même date manque pour comparer les capacités.

**F034 · C133 · S156 · HIL-06** · [C3-04](../porto_traversees/recit.md#C3-04)

Le bâtiment chargé des vivres répond au problème de la durée du trajet. Le distinguer de la caravelle et des deux naus explique mieux l’armement qu’un catalogue de coques.

**F035 · C188 · S157 · HIL-07** · [C3-04](../porto_traversees/recit.md#C3-04)

Pyrard observe un service régulier. Conserver son vocabulaire pour décrire les départs qu’il connaît sans le reporter sur la flotte de 1497.

**F036 · C189 · S157 · HIL-06** · [C3-04](../porto_traversees/recit.md#C3-04)

Opposer dans le témoignage de Pyrard l’expédition extraordinaire au voyage ordinaire. Le galion de Biscaye permet de saisir la possibilité d’un renfort.

**F037 · C190 · S158 · HIL-06** · [C2-05](../porto_traversees/recit.md#C2-05)

Garder le port de départ de l’Armada et le mois de mai. L’intervalle depuis la lettre de janvier rend plausible la question du ravitaillement sans identifier de cargaison.

**F038 · C191 · S159 · HIL-06** · [C2-05](../porto_traversees/recit.md#C2-05)

Les brûlots situent le lecteur au large de Calais. Le lien avec les fûts de Porto reste à démontrer. Abréger le combat si aucun rôle du contingent portugais n’est documenté.

**F045 · C198 · S166 · HIL-05** · [E3-02](../porto_traversees/recit.md#E3-02)

L’abstinence de viande élargit la clientèle potentielle de plusieurs poissons. Faire intervenir le sel et le temps de transport pour expliquer pourquoi la morue peut la servir.

**F046 · C199 · S167 · HIL-03** · [E3-02](../porto_traversees/recit.md#E3-02)

Le salage à bord décale le travail à terre. Situer cette méthode dans une campagne donnée avant le passage aux séchoirs portugais.

**F052 · C204 · S171 · HIL-06** · [E3-05](../porto_traversees/recit.md#E3-05)

Préciser le stock canadien de morue du Nord concerné en 1992. Le lecteur peut alors se demander d’où viennent les autres approvisionnements.

**F053 · C205 · S172 · HIL-01** · [E3-05](../porto_traversees/recit.md#E3-05)

Les 18 000 tonnes de 2024 fixent une limite de reprise de la pêche commerciale. Maintenir le mot plafond et relever séparément les débarquements.

**F055 · C207 · S174 · HIL-01** · [E3-05](../porto_traversees/recit.md#E3-05)

Employer le futur de la décision pour la campagne 2026–2027. Le quota de 59 000 tonnes n’autorise aucun bilan de la reconstitution du stock.

**F056 · C208 · S175 · HIL-07** · [E3-06](../porto_traversees/recit.md#E3-06)

Le raisonnement sur le dénominateur est déjà explicite. Garder le chiffre des expéditions norvégiennes vers le Portugal et la question inverse laissée ouverte sur les importations portugaises.

**F057 · C209 · S176 · HIL-04** · [E3-06](../porto_traversees/recit.md#E3-06)

Nommer au moins une des deux boutiques visitées par JPN pour donner une adresse à la scène. L’échantillon ne mesure aucune demande nationale.

**F060 · C210 · S178 · HIL-06** · [E3-05](../porto_traversees/recit.md#E3-05)

Les noms de deux voiliers transmettent la mémoire de la flotte blanche. Pour mesurer sa capacité, demander le tonnage du rôle des navires sur une campagne.

**F061 · C211 · S179 · HIL-04** · [E3-04](../porto_traversees/recit.md#E3-04)

Garder la succession salage puis séchage comme cadre de la fiche de spécialité actuelle. Elle explique le geste des travailleuses sans dater une recette de 1773.

**F066 · C216 · S184 · HIL-05** · [D3-01](../porto_traversees/recit.md#D3-01)

L’église des Clérigos fournit le point de départ du chantier en 1732. Le nom de Nasoni rattache les deux édifices. La commande et le paiement doivent rester distingués.

**F070 · C220 · S188 · HIL-05** · [A2-06](../porto_traversees/recit.md#A2-06)

Les cantigas fixent une tradition littéraire partagée. Garder un exemple bref avant le changement d’échelle vers les pratiques de chancellerie.

**F072 · C222 · S190 · HIL-05** · [A2-07](../porto_traversees/recit.md#A2-07)

En Galice, la progression du castillan à la fin du XVe siècle concerne les actes. Conserver le contraste avec la conversation entre voisins sans prétendre en reconstituer les mots.

**F075 · C225 · S193 · HIL-03** · [C2-06](../porto_traversees/recit.md#C2-06)

Donner au pastel une destination précise, les teinturiers anglais ou flamands. Cette deuxième marchandise rompt l’assimilation de toutes les îles au modèle sucrier.

**F078 · C228 · S196 · HIL-06** · [C4-06](../porto_traversees/recit.md#C4-06) et [D3-05](../porto_traversees/recit.md#D3-05)

Nommer ensemble les forces françaises et espagnoles de 1807. Le revirement de 1808 ne se comprend que si la coalition initiale est claire.

**F083 · C233 · S199 · HIL-01** · [D3-05](../porto_traversees/recit.md#D3-05)

Dater la proclamation du 19 juin 1808. Sa portée déclarative devient visible quand les troupes françaises reprennent ensuite la ville.

**F085 · C235 · S201 · HIL-06** · [D3-05](../porto_traversees/recit.md#D3-05)

Faire apparaître les alliés espagnols en 1809 après les avoir vus entrer en agresseurs en 1807. Les effectifs et le commandement local appellent un ordre de bataille.

**F092 · C242 · S202 · HIL-01** · [E2-07](../porto_traversees/recit.md#E2-07)

La succession de 1968 permet de suivre le maintien du régime jusqu’en 1974. Pour parler d’un assouplissement, établir une mesure précise et des effets locaux.

**F101 · C251 · S210 · HIL-05** · [A2-07](../porto_traversees/recit.md#A2-07)

Le registre ouvert en 1291 offre une mesure limitée de la rareté du latin. Conserver cette borne documentaire avant d’élargir aux habitudes de tout un royaume.

**F104 · C254 · S213 · HIL-02** · [C2-07](../porto_traversees/recit.md#C2-07)

Attribuer explicitement à la synthèse onusienne le constat d’îles inhabitées à l’arrivée des Portugais. L’absence de population permanente laisse ouverte la question des passages antérieurs.

**F106 · C256 · S215 · HIL-06** · [C2-07](../porto_traversees/recit.md#C2-07)

Rendre aux habitants des Canaries le rôle d’adversaires sur le terrain. La concurrence entre Castille et Portugal n’explique à elle seule ni la durée ni la diversité des résistances.

**F109 · C259 · S218 · HIL-03** · [D3-04](../porto_traversees/recit.md#D3-04)

Les 37 306 pipes expédiées en 1808 servent de dénominateur à la part des maisons britanniques. Maintenir le chiffre à côté des 1 817 pipes pour conserver un calcul contrôlable.

**F110 · C260 · S218 · HIL-03** · [D3-04](../porto_traversees/recit.md#D3-04)

Rendre le quart de recul vérifiable. Les 11 552 pipes perdues se comparent à 48 858 l’année précédente. La fraction est ainsi de 23,6 % environ.

**F118 · C268 · S225 · HIL-05** · [E2-06](../porto_traversees/recit.md#E2-06)

L’exil forcé de l’évêque de 1959 à 1969 suffit à montrer la capacité du régime à éloigner un prélat. La proximité de la mobilisation électorale de 1958 demande un lien documentaire avant toute explication commune.

**F119 · C269 · S226 · HIL-04** · [E2-07](../porto_traversees/recit.md#E2-07)

Conserver la motivation de Luís Rego à la première échelle, celle d’un individu. Son refus de la mobilisation ne permet d’attribuer ni une destination militaire déterminée ni ce motif à tous les migrants.

**F122 · C272 · S229 · HIL-05** · [A2-06](../porto_traversees/recit.md#A2-06)

Le bail du chapitre de Tui nomme un couple. Le nom des preneurs ouvre une question sur les appartenances. Pour connaître la langue juridique de l’acte, il faut son original.

**F124 · C274 · S231 · HIL-07** · [C2-06](../porto_traversees/recit.md#C2-06)

Garder le corsaire comme révélateur d’une route effective en 1518. Il intercepte du sucre transporté vers les Flandres par un bateau de Porto. L’île de production reste inconnue.

**F133 · C283 · S238 · HIL-08** · [A1-03](../porto_traversees/recit.md#A1-03)

Conserver la distinction entre tesson ancien et dépôt en place. Elle empêche de donner une date de fondation à partir des plus vieux objets retrouvés.

**F134 · C284 · S238 · HIL-04** · [A1-03](../porto_traversees/recit.md#A1-03)

Deux maisons circulaires et une voie permettent une première scène sur la hauteur. Leur proximité ne permet pas de restituer un plan de ville complet.

**F135 · C285 · S239 · HIL-06** · [A1-03](../porto_traversees/recit.md#A1-03)

Les réfections font de la muraille un ouvrage de plusieurs époques. Rendre lisible l’intervalle entre âge du Fer et Antiquité tardive pour éviter une image de forteresse bâtie d’un seul jet.

**F137 · C287 · S241 · HIL-08** · [A1-03](../porto_traversees/recit.md#A1-03)

Maintenir la proposition d’Alarcão au conditionnel. Le nom du lieu d’embarquement sur la rive opposée fournit une hypothèse intelligible à éprouver par les itinéraires.

**F138 · C288 · S242 · HIL-04** · [A1-03](../porto_traversees/recit.md#A1-03)

Attribuer au musée l’interprétation résidentielle des mosaïques. Un sol riche ne suffit pas à identifier le métier du propriétaire de la maison.

**F155 · C305 · S252 · HIL-07** · [D2-01](../porto_traversees/recit.md#D2-01)

Le mariage de 1387 rend l’alliance visible dans la cathédrale de Porto. Garder la date de Windsor à part pour éviter de transformer la cérémonie en origine juridique de l’accord.

**F159 · C309 · S255 · HIL-08** · [C2-04](../porto_traversees/recit.md#C2-04)

La légende des tripes vaut pour la représentation du sacrifice collectif. La première attestation du surnom et l’alimentation réelle des équipages relèvent de deux enquêtes séparées.

**F165 · C315 · S261 · HIL-05** · [D3-01](../porto_traversees/recit.md#D3-01)

La croix de fer marque l’achèvement de la tour en 1763. Préserver la confrérie commanditaire et se garder de déduire du voisinage avec les négociants une source de financement.

**F176 · C326 · S272 · HIL-08** · [E2-02](../porto_traversees/recit.md#E2-02)

Faire entendre les deux vies de la marche, réponse à l’ultimatum en 1890 puis hymne officiel en 1911. Toute exécution lors du soulèvement de 1891 demanderait un témoignage particulier.

**F179 · C329 · S274 · HIL-02** · [E2-01](../porto_traversees/recit.md#E2-01)

La date du bâtiment et les azulejos donnent à la gare une dimension commémorative. Distinguer le jour d’inauguration du début de la circulation des trains.

**F183 · C333 · S278 · HIL-04** · [E2-06](../porto_traversees/recit.md#E2-06)

La foule de mai 1958 montre qu’une opposition peut se manifester à Porto. Une réception rapportée par la presse ne mesure pas un résultat électoral.

**F188 · C338 · S283 · HIL-08** · [E4-04](../porto_traversees/recit.md#E4-04)

L’écart entre 2001 et 2005 distingue le calendrier de la capitale culturelle et celui de l’ouvrage de Boavista. Conserver ce décalage plutôt que de suggérer des retombées touristiques immédiates.

**F190 · C340 · S285 · HIL-03** · [E4-04](../porto_traversees/recit.md#E4-04)

Garder 4,8 millions de nuitées comme ordre de grandeur municipal de 2022. Vérifier les hébergements couverts par la série avant d’en tirer un taux de croissance.

**F191 · C341 · S286 · HIL-03** · [E4-04](../porto_traversees/recit.md#E4-04)

Les 6,3 millions de nuitées de 2024 concernent toute la commune. Le contraste entre les anciennes paroisses du centre et le reste de la ville demande le ratio local de F304.

**F201 · C351 · S292 · HIL-01** · [C1-05](../porto_traversees/recit.md#C1-05)

La suppression du tribunal de Porto en 1547 clôt un épisode local. Pour suivre la coercition au-delà de cette date, identifier la juridiction qui reprend les dossiers.

**F206 · C356 · S297 · HIL-03** · [E3-04](../porto_traversees/recit.md#E3-04)

Le retournement des couches transforme une définition technique en travail visible. Maintenir la distinction entre le cahier actuel de la spécialité et l’exposition consacrée aux ouvrières.

**F207 · C357 · S298 · HIL-04** · [E3-06](../porto_traversees/recit.md#E3-06)

L’emballage avant Noël à Porto donne une fin au trajet du produit. Le papier qui recouvre le poisson rappelle utilement ce que le passant ignore de son origine.

**F290 · C440 · S378 · HIL-03** · [D3-07](../porto_traversees/recit.md#D3-07)

Garder la dissociation entre prête-nom documenté pour l’Angleterre et consignataire inscrit au Brésil. Toute réattribution d’un chargement précis exige une pièce comptable.

**F293 · C443 · S381 · HIL-01** · [E2-01](../porto_traversees/recit.md#E2-01)

Le maintien du nom de São Bento après le couvent donne un exemple de continuité urbaine. Le titre de propriété et les conditions de sa cession restent à vérifier.

**F305 · C455 · S393 · HIL-04** · [E4-04](../porto_traversees/recit.md#E4-04)

Maintenir décembre 2024 comme date d’effet du tarif de trois euros. Pour mesurer la recette, chercher les nuits imposables après exemptions et la date d’encaissement.
