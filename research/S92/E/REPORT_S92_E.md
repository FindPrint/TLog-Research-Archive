# S92-E — faisabilité d'un contrat H8 multiflux, sans nouveau moteur

## Décision technique

La candidate R2 V3.4.0 (SHA-256
`e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e`)
contient déjà les deux primitives nécessaires :

| Entrée existante | Rôle réel | Limite |
|---|---|---|
| `--s57-multiflux` / `s57_multiflux_contract` | clés rationnelles exactes, support commun, budgets, rôles cible/axe/contrôles/flux déclarés, indices/masks, avertissement de copie | pas d'analyse H8 par champ ; pas de fenêtre temporelle commune automatique, pas de cutoff d'acquisition ; l'intersection exacte ne prouve ni complétude d'une grille ni indépendance |
| `--h8` / `h8_analyze` | registre typé H8, 29 champs, fenêtres explicites, C7/C8 par champ | un seul vecteur par appel, pas de relations entre sources ni de famille nulle jointe |
| `--prospective` | calcul de préfixe par nombre de slots sur une série | le nombre de slots n'est pas un instant physique commun à plusieurs instruments |
| `--s19-axis` | compatibilité numérique des coordonnées relatives | ne prouve ni simultanéité, ni co-acquisition |
| `--multiaxis` | analyses descriptives d'axes/contrôles dans une table | ne qualifie pas à lui seul les clés, les groupes et les disponibilités de plusieurs flux |

Il n'est pas nécessaire de créer un autre moteur d'estimation.
Le prototype expérimental externe `joint_h8_audit.py` appelle les **vraies
CLI** multiflux et H8 du fichier figé, avec un seul registre H8. Seul
l'adaptateur de sélection temporelle réutilise le parseur exact
`_s57_mf_time` (API interne épinglée par SHA) pour couper les préfixes
avant les deux commandes publiques. Aucun calcul d'estimateur, d'axe
causal, de seuil ou de score prédictif n'est réimplémenté.

## Contrat proposé expérimentalement

1. Déclarer l'horloge et le groupe, l'unité et le rôle de chaque flux.
   L'axe-observable (par exemple contrôle physique) est une **mesure**,
   séparée du timestamp physique. Un rôle ne prouve pas une cause.
2. Déclarer une origine et un pas décimaux en secondes, et un cutoff
   exclusif de grille avant analyse. Chaque flux ordonné est retenu
   seulement avant ce cutoff, au moyen des clés rationnelles du moteur.
   Le parseur lit le JSON syntaxique et la première clé frontière ;
   aucune valeur du suffixe n'est évaluée. La déclaration de l'ordre
   reste nécessaire et non certifiée ; un flux injustement étiqueté comme
   contemporain peut toujours cacher une information future.
3. Appeler S57 sur les vrais slots du préfixe, sans générer
   d'acquisitions. Il retourne le support conjoint et les avertissements
   de lignée. Les compteurs du fichier complet sont omis afin de ne pas
   faire entrer les acquisitions futures dans le rapport. Le budget
   est donc un minimum sur les slots réellement fournis dans le préfixe.
4. Sur une grille explicitement choisie, chaque lecture est :
   **OBSERVED_VALID**, **OBSERVED_MISSING** ou **NOT_OBSERVED**. Les
   deux dernières sont des slots null pour la batterie H8, sans
   interpolation, imputation, tri ni compaction. Les lectures hors grille
   restent comptées ; une grille plus grossière est un choix explicite,
   pas une acquisition supplémentaire ni un gain informationnel.
5. Déclarer les fenêtres micro/méso/macro par bornes de cette grille,
   non par rangs arbitraires de chaque instrument. Le début/fin de chaque
   support et l'étendue de temps se déduisent du pas déclaré et des slots
   réellement utilisés. Les rapports sur la même fenêtre ne deviennent
   pas nécessairement des échantillons indépendants. Une intersection
   S57 positive sur les clés du préfixe ne signifie pas que toutes les
   lectures attendues sur la grille et à tous les horizons existent.
6. Calculer séparément le H8 de chaque rôle. Une mesure peut être
   disponible pour un rôle quand un autre est manquant. **Aucun rapport
   H8 conjoint agrégé et aucun score inter-rôles n'est produit.**
   La qualification C8 et les supports internes adaptatifs existants
   restent visibles pour chaque champ. Une grille commune ne certifie
   ni même plongement interne, ni même estimand.
7. C7 : fournir un ensemble de réalisations externes avec provenance
   et même contexte déclaré. Exiger l'ensemble des rôles, clés,
   horloge, groupe, unité et masque fini identiques sur tout le préfixe
   de chaque réalisation, y compris les lectures hors grille. Si
   une seule réalisation/role échoue, la famille entière est refusée,
   aucun sous-ensemble opportuniste n'est testé. Les références
   admissibles sont transmises séparément à H8, qui conserve son rang
   adaptatif et Holm par rôle. Le modèle joint n'est **pas** évalué
   statistiquement : il est impossible d'interpréter ces p-rangs
   comme une p-valeur commune ou une famille Holm entre rôles. Les
   réalisations multiples n'établissent pas leur échangeabilité.

## Pourquoi tester les copies explicites ?

Le rôle cible ne doit pas être silencieusement confondu avec un flux
ou un contrôle. L'ancien S57 signale déjà la copie cible et certaines
relations affines exactes sur le support complet. Il ne garantit pas la
déduplication affine de toutes les paires de prédicteurs, ni la
reconnaissance d'une copie bruitée, d'une transformation non linéaire
ou d'une variable future camouflée. Le prototype permet une paire
de diagnostic explicitement déclarée (cible **diagnostique**, et non
cible de prédiction). Elle réutilise le même contrat exact ; elle ne
modifie pas le rôle scientifique de la cible principale. Les
diagnostics portent sur le préfixe entier, et ne garantissent pas une
relation identique sur chaque sous-fenêtre de la grille. Le contrôle
d'alias est un avertissement, jamais une preuve de fuite/causalité
ou d'indépendance.

## Périmètre volontairement restreint

- Ce prototype accepte les timestamps ordonnés déclarés uniquement ;
  pas de fusion automatique de nuages non ordonnés, d'axes latents,
  d'IDs d'échantillon ou d'horloges hétérogènes. Le moteur H8 peut déjà
  traiter d'autres axes séparément.
- Pas de correction implicite de cadence, de phase, de retard ou
  d'incompatibilité d'unité. Si les clés ne tombent pas sur une grille
  déclarée, aucun regroupement automatique ne crée une nouvelle
  observation. Un emploi futur sur des cadences asynchrones exige un
  contrat de temps physique et de disponibilité, pas une simple jointure.
- L'égalité du groupe dans le modèle externe désigne ici un contexte
  apparié déclaré, non une preuve de même acquisition ou d'indépendance.
  Les contraintes sont conservatrices et refusent certains modèles
  autrement légitimes. Ne pas renommer des groupes pour contourner
  la qualification.
- H8 existant refuse une batterie sur un vecteur qui contient une
  lacune ; il ne faut pas masquer les refus des instruments plus lents.
  Une méthode tolérante aux trous serait une hypothèse méthodologique
  distincte à valider à même budget.
- Le rapport complet contient des clés, noms et valeurs d'entrées
  issus de S57 ; il n'anonymise pas les données. Les fixtures de
  cette archive sont intégralement artificielles. Le mode S89
  counts_only est disponible pour des diagnostics de support
  agrégés et ne garantit pas à lui seul l'anonymat.
- L'outil V3.4.0 n'est **pas modifié**. Ce prototype externe de
  faisabilité ne doit pas être assimilé à une nouvelle release,
  une nouvelle voie de calcul ou une validation d'une cascade.
  Les campagnes scientifiques S92 sont distinctes.

## Recommandation pour une éventuelle intégration future

Après les résultats scientifiques, et seulement si le contrat répond
à un besoin réel, intégrer l'entrée multiflux de H8 **avant** le
registre et les calculs de fenêtres. Réutiliser les mêmes parsers,
support conjoint S89 et qualification de batterie S57 ; une seule
source de vérité pour les 29 champs et les huit rubriques. Ajouter au
besoin la durée d'exposition par instrument, l'instant de disponibilité,
les unités de contrôle, les rôles et les contextes. Afficher séparément
support acquis, support de grille, support complet joint, et support
interne propre à chaque estimateur. Le choix de la cadence et l'utilité
des mesures supplémentaires doivent être évalués à budget égal.
Ne pas créer une classe supplémentaire, ni agréger les ancres.

Un éventuel test d'interactions doit déclarer les réalisations
nulles **conjointes**, la structure à préserver (marge, autocorrélation,
contexte, dépendance entre instruments), la famille de tests entre
rôles, les unités comparables et les données réservées. C8 doit pouvoir
refuser les situations non identifiables. Les sorties H8 actuelles ne
constituent ni un détecteur de causalité, ni un test d'une taxonomie
physique, ni une calibration universelle de D ou de la référence 4.

## Contre-exemples et limites du support

Le supplément `test_caveats.py` (8/8 assertions) utilise les mêmes
commandes publiques. Une copie exacte de la cible déclenche
`CAUTION_TARGET_COPY_CANDIDATE` ; une copie affine non constante
déclenche `CAUTION_AFFINE_TARGET_COPY_CANDIDATE`, sans invalider
artificiellement le constat de support exact. Une variable synthétique
constituée de la prochaine valeur de la cible, puis estampillée avec
le timestamp courant, conserve le statut de rôles déclarés/lignée non
vérifiée. L'usage prédictif est toujours `NOT_QUALIFIED_NO_PREDICTIVE_FIT`.
Sans trace indépendante de disponibilité, le moteur ne peut découvrir
cette fuite masquée à partir des clés seules. L'échantillon présent
peut être trompeur même si aucune ligne future n'est effectivement lue.

Un seuil minimal de 80 observations jointes est aussi refusé par S57
quand le préfixe en contient 64, même si les grilles de fenêtres sont
toutes complètes. Le statut de complétude est **descriptif**, pas
l'autorisation de mener une analyse conjointe. Ne pas confondre
complétude géométrique, minimum choisi par le déclarant, et puissance
statistique.

La première exécution R0 a révélé une erreur de construction du
témoin d'axe externe : partage d'une même liste Python entre
observation et réalisations nulles. Le `deepcopy` conservait cette
aliasisation ; modifier le nul modifiait l'observation, de sorte
qu'aucun désalignement n'était effectivement introduit. L'échec
et le code R0 sont conservés. R1 corrige uniquement la copie des
listes dans le générateur, sans modifier les critères gelés ni la
logique d'analyse, voir `ERRATA.md`. Aucun monolithe n'est modifié.

### Qualification explicite renforcée par revue indépendante

La revue de code sans calcul a relevé que la primitive historique
S57 autorise un groupe par défaut et qu'un nombre JSON flottant peut
déjà être arrondi avant la conversion rationnelle exacte. Le prototype
R2 refuse explicitement un groupe absent/vide et une coordonnée de
grille ou timestamp consommé qui n'est pas un entier ou une chaîne
décimale exacte. Les valeurs des instruments peuvent rester des
flottants ; on n'attribue pas une précision temporelle fictive aux
nombres arrondis. Les réalisations externes subissent la même garde.
Cette correction de contrat est confinée à l'adaptateur externe,
sans changement du monolithe ni de l'expérience scientifique.

## Résultats chiffrés sur les témoins logiciels

| Témoin artificiel | Intersection valide S57 préfixe | Grille micro / méso / macro | Résultat |
|---|---:|---|---|
| 2 flux au pas 0,25 s, grille 64 | 64 | 32/32 ; 48/48 ; 64/64 | 28 champs disponibles sur chaque rôle macro, respectivement 25 et 26 rangs C7 accessibles pour x/y sur deux réalisations externes appariées. Aucun p conjoint. |
| 3 flux, cadence contrôle moitié | 32 | 16/32 ; 24/48 ; 32/64 | 32 slots contrôle non acquis, 1 slot cible manquant. Cible et contrôle non estimables sur les fenêtres F3, flux x seul : 22 champs méso, 26 macro. Ne pas interpréter le support S57 positif comme H8 commun. |
| 4 rôles déclarés, grille pas 2 s | 64 | 16/16 ; 24/24 ; 32/32 | Les 32 lectures hors grille par rôle sont comptées séparément. Les fenêtres brèves sont non estimables; macro 17 champs chacun sur axe, contrôle et flux, 18 sur cible. Alias affine signalé. |
| Référence externe, masque inégal | 64 | 32/32 (micro) | Famille refusée, aucune p-valeur partielle par rôle. |
| Horloges distinctes | non estimable | aucune | S57 refuse le support qualifié et le prototype ne lance pas H8. |

Les fenêtres 32, 48, 64 du premier témoin représentent des durées
nominales de grille de 8, 12, 16 secondes (étendue premier/dernier
timestamp : 7,75, 11,75, 15,75 secondes). L'étendue numérique n'est
pas une durée d'exposition indépendante. Dans le troisième témoin,
utiliser une grille explicitement deux fois plus grossière conserve
32 des 64 lectures par rôle et n'autorise pas à en déclarer 64 sur
l'analyse commune.

Les autres témoins vérifient le refus global du nul à axe décalé, du
rôle de référence manquant, des rôles primaires inconnus ou incomplets,
et l'invariance du préfixe malgré des valeurs futures non numériques
dans les historiques observés et nuls. Les qualificatifs d'axe
physique, horloge, C7, C8 et copie affine restent distincts.
Les champs non estimables sont conservés dans le registre au lieu
d'être remplacés par zéro. Les résultats détaillés sont dans
`result.json` et `summary.json`.

Contrôles : **60/60 assertions préfixées**, **8/8 assertions
supplémentaires** sur copies/fuite/minimum, **7/7 garde de déclaration
R2** (groupe absent/vide, flottants de grille/timestamp, référence
externe ambiguë). Les tests ne sont pas des réplications scientifiques
indépendantes ; aucune réserve S92 n'a été lue.

Deux réalisations externes ne constituent pas une calibration
statistique suffisante : le plancher de rang bilatéral est 2/3,
avant Holm. Aucun signal significatif ou gain scientifique n'est
revendiqué par les 25/26 rangs techniquement disponibles.

Aucune mesure indépendante de confinement (C1) ou de ralentissement
physique (C4) n'est déclarée dans ces fixtures ; ces rubriques demeurent
non estimables. C2/C3/C5/C6 conservent les familles pilotes historiques
et leurs champs bruts. C7 est uniquement la référence statistique
conditionnelle et C8 ne certifie pas la nature physique des champs.

Les sorties brutes de chaque CLI H8 sont volontairement conservées
pour la preuve, donc le même registre sérialisé apparaît plusieurs fois.
Ce ne sont pas des registres concurrents : la source des noms et des
classes est l'unique registre H8 de R2. Une intégration éventuelle
pourrait le publier une seule fois et pointer vers ses champs. Le
`typed_contract` effectif par champ et backend reste toutefois
prioritaire : F3 et natif peuvent partager un nom sans mesurer
exactement la même grandeur. Le prototype impose un backend explicite
commun à une requête et n'interchange pas les deux.

Le rejeu complet sur le prototype final R2 reproduit exactement les
2,8 Mio du résultat R1, **à l'octet près**. Le supplément caveats
est également identique à l'octet près. L'interface CLI du prototype
elle-même a été exécutée en support-only sur le témoin à quatre rôles.
Les deux routes publiques de V3.4.0 sont bien appelées dans le rejeu.
L'empreinte du monolithe R2 est identique avant/après ; aucun fichier
du moteur n'a été modifié. Le test a été effectué sur Linux x86-64,
Python 3.12.16, NumPy 2.3.5 et SciPy 1.17.0, BLAS un seul fil ;
on ne prétend pas à l'identité bit-à-bit entre plateformes.
