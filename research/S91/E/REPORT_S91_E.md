# S91-E — H8 comme parcours principal du monolithe universel

## Décision d'architecture

La V3.3.2 d'origine conserve un registre H4 et de nombreuses commandes
historiques, avec des extensions techniques. L'outil peut être utilisé
par un humain, mais la théorie élargie H8 n'organisait pas l'entrée
principale. La V3.4.0 candidate remédie à ce défaut d'ergonomie **sans
réécrire les 29 algorithmes, ni imposer une taxonomie physique**.

La section 03A, placée immédiatement après le registre 03, définit
une carte typée des huit rubriques et le contrat analytique principal.
La table de dispatch statique 23 contient une seule fonction pour
`--h8` et son alias `--analyze`. Le chemin de calcul est :

```
déclaration d'observation et fenêtres
  → qualification exacte de l'axe et des slots
  → représentation brute ou option brute/tendance/résidu
  → batterie qualifiée existante (natif ou F3 explicite)
  → C1/C4 mesures déclarées + C2/C3/C5/C6 champs individuels
  → C7 nuls déclarés (mêmes traitements) + C8 qualifications par champ
  → références théoriques/statistiques/modèle externe séparées
  → rapport strict JSON, jamais une conclusion physique automatique
```

Il s'agit d'une refonte du parcours principal et du registre de
présentation, pas d'une fusion numérique des moteurs ni d'une réécriture
des fonctions historiques. Les voies F1/F2/F3, leurs choix statistiques
et tous les tests intégrés historiques restent disponibles. Le fichier
unique préserve une carte historique H4 séparée : C1 historique
correspond à H8-C2, C2 à H8-C3, C3 à H8-C5 et C4 à H8-C6. C1/C4
reçoivent uniquement des observables déclarées et, optionnellement,
des proxys qualifiés distincts ; C7/C8 sont transversales.
Les six axes H8 sont compatibles, non exclusifs, sans ordre linéaire.

## C7 et modèle de référence

Aucun nul automatique par défaut. Permutation, IAAFT et références
externes déclarées sont des alternatives explicites dans le même
contrat. Les répétitions de permutation/IAAFT sont issues d'une graine
fixée et chaque famille possède sa propre hypothèse. Chaque réalisation
subit les mêmes fonctions et fenêtres que l'observation. Si les slots
externes ou la tolérance spectrale ne sont pas respectés, la famille
est refusée sans sélection post hoc de seuls substituts avantageux.
Les tirages IAAFT ne garantissent ni exactitude spectrale ni
échangeabilité. Les p-rangs bilatérales utilisent +1, comptent les
ex aequo, indiquent la résolution et sont ajustées par Holm sur tous
les champs numériques déclarés, y compris les refus. Aucune p-valeur
pour la catégorie SpectralRegime. Un modèle externe déterministe ou
ensemble non échangeable est une référence descriptive, pas un test.
L'échangeabilité telle que déclarée par l'utilisateur n'est jamais
certifiée par le code.

L'option `reference_model` nomme un comparateur et sa provenance sans
exécuter de modèle. Les séries externes alignées, elles, sont
effectivement calculées avec la batterie ; leur rang reste conditionnel.
Les modèles AR/periodiques ou physiques externes sont ainsi utilisables
sous réserve que l'utilisateur fournisse les réalisations et provenance,
sans prétendre que le logiciel a appris ou choisi le bon nul.

## C8 et référence 4

La métrologie par champ est celle de la batterie qualifiée, enrichie
des deux cartes. Elle conserve les quantités, unités, disponibilités,
supports connus et dépendances algébriques. Le support extérieur commun
n'est pas la preuve de l'indépendance des observations, ni de supports
internes identiques. Les estimateurs peuvent choisir un plongement
adaptatif, un nombre de vecteurs ou un plateau différents.

T_log de référence 4 n'est calculé que lorsque l'appelant fournit
une dimension et une taille explicitement définies. Aucune conversion
automatique de PCA, entropie, Lyapunov, spectre, pente ou catégorie en D.
La référence statistique C7 par champ n'est pas une dimension critique
commune. Le contrat de calibration scalaire existant peut être
demandé séparément avec ancres D externes et couplage brut positif;
son résultat ne remplace jamais automatiquement 4. La théorie originale
et sa V2.4 restent inchangées à l'octet, H8 S75 reste une hypothèse
référencée distinctement.

## Limites du parcours principal

- Fenêtres micro/méso/macro déclarées en slots, pas des échelles
  physiques automatiquement déduites ; un cutoff exclusif n'est pas
  une preuve de provenance temporelle.
- Un rapport brut/tendance/résidu explicite compare un seul bloc
  contigu commun. Si le bloc ne peut être établi, refaire une analyse
  brute séparée : aucune compaction, imputations ou choix post hoc.
- Ni les deux comparateurs F1/F2 ni F3 ne certifient une classe H8.
- Pas de découverte de transition physique automatique, d'inférence
  causale ni de prédiction validée. Les observations peuvent partager
  des sources non documentées; C8 ne peut pas certifier l'indépendance.
- La route principale H8 traite une série déclarée; elle ne fusionne
  pas brutalement l'analyse externe multiflux et les anciens protocoles.
  Les outils spécialisés restent accessibles. Les campagnes scientifiques
  S91 restent extérieures à l'exécutable.
- Interface JSON stricte ; conversion CSV documentée avec le lecteur
  historique exact, non une nouvelle implémentation de lecteur.
- Export des résultats peut être sensible. Ce rapport n'anonymise
  pas le contenu utilisateur; aucune publication ni transfert implicite.

## Statut et contrôles

Le parent V3.3.2 est gelé (SHA-256
`ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225`).
Les résultats d'intégrité et les contrôles techniques figurent
dans les fichiers JSON associés. Le protocole de tests est fixé et
haché antérieurement au build; l'extension du modèle externe a son
propre script gelé avant la modification. Un premier candidat
intermédiaire est conservé distinctement, non livré comme version active.
Les contrôles sont purement logiciels et ne consomment aucune réserve
scientifique. H8 demeure candidate et n'est pas promue automatiquement.

## Revue indépendante et révision de qualification R1

L'audit indépendant S91-EI a reconstruit exactement 925 contrôles de rangs,
mais identifié un défaut de transparence important : malgré des slots
externes identiques, 7 champs natifs et 8 F3 ont adopté des supports
internes différents entre l'observation et les substituts du témoin.
Par exemple, TwoNN natif utilisait un délai tau=4 observé contre tau=1
sur les substituts dans leur témoin. Le rang adaptatif reste calculable
avec la même règle algorithmique sous échangeabilité, mais ne permet
pas de comparer un estimand à support intérieur fixe.

La première candidate 4a5ba460efe534a235a22a07103a40fddd5d076e7657396c3020bb3da6b7fa7e
est conservée intacte. R1 ajoute la qualification et les métadonnées des
supports disponibles, non un nouvel estimateur. Les métadonnées
identiques ne suffisent toujours pas à certifier la même sélection
interne. Les champs déclarent donc le rang adaptatif, la comparaison
d'informations effectivement exportées, et le rang fixe **null**
(non établi). Des sous-échantillons peuvent être identifiés par hash
de slots, sans recopier les observations.

R1 indépendante : 712/712 contrôles, les 15 divergences initiales
signalées, rangs/tails/Holm inchangés, aucun rang fixe fabriqué.
SHA-256 R1 : 46b75c055ee2dac29fee2b8dbedd11d60d3f7eb87c7927a82bef2ce39a742704.

Un autre témoin a démontré un défaut d'étiquette C7 sur le nul externe :
une valeur manquante sur un slot pourtant aligné numériquement pouvait
donner `same_external_support=true`, `DESCRIPTIVE_RANK_CONDITIONAL`
et aucune raison explicite, alors que zéro p-valeur était estimable.
Le test fixé avant correction échoue sur R1 et passe sur R2, qui conserve
les 28 tests numériques déclarés dans Holm, n'invente aucune p-valeur
et refuse la famille avec `NULL_FINITE_MASK_DIFFERS`. R2 ne modifie que
`_h8_null_family` (contrôle de masque et drapeau). R0/R1 restent intacts.

**Fichier recommandé** (R2, V3.4.0 candidate-s91) :
927 280 octets, 23 537 lignes, SHA-256
`e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e`.
Il comporte 25 sections ; 20/24 sections historiques conservent leur
empreinte, 365/368 anciennes fonctions de premier niveau sont identiques
(les trois changements sont main, manifeste et inventaire des capacités).
Les deux textes historiques et le registre H4 sont intacts.

### Résultats de vérification R0, R1, R2

- R0 : 379/379 vérifications H8 préfixées ; 10 assertions composées
  de référence externe ; 27/27 anciennes interfaces ; 242/242 tests
  intégrés ; 5 067/5 067 régressions S89.
- R1 : 379/379 H8 ; 10 assertions composées de référence externe ;
  238/238 qualification support interne ; 27/27 anciennes interfaces ;
  242/242 tests intégrés. Modification AST limitée à une fonction H8
  et une fonction auxiliaire ajoutée. 
- R2 : 379/379 H8 ; 10 assertions composées sur références externes ;
  238/238 support interne ; 5/5 assertions du témoin de masque fini ;
  27/27 anciennes interfaces. Construction déterministe rejouée,
  sceaux 25 sections, théorie et registre H4 vérifiés. Le guide CSV
  a réellement été exécuté sur 128 lignes, trois fenêtres de 48, 80
  et 128 lectures chacune, et 29 champs par fenêtre.

Les assertions du script externe sont composées ; son compteur gelé
affiche 12, mais comporte précisément dix instructions assert. Il ne
faut pas additionner les banques de tests comme des expériences
indépendantes : certains témoins se recoupent. Les fichiers de preuve
portent leurs SHA respectifs. Les deux audits indépendants distincts
sont conservés dans les archives S91-EI :

- R0 : `6d5ab36ede6e99daec0a2051f6aaeadd16a6cc4df2a4e33c36023cea02a5170e`.
- R1 : `c720e57ce2d8892c4ce292c0a86b9e13c45da8b5c4d92376dc7774bbb856fa46`.

Le fichier livré est la seule source recommandée, **R2** ; les
révisions non promues ne sont pas des outils opérationnels concurrents.

Les derniers contrôles R2 sont réussis : **242/242 intégrés** (dont 49
natifs, 24 rapides, 9 F3, 160 extensions) et **5 067/5 067** régressions
S89 directement sur le fichier livré. L'audit indépendant R2 est
distinct : **733/733** assertions, comparaison canonique R1/R2 5/5
identique sur les cas admissibles, nouveau refus du masque reproduit
sur les variantes échangeable et non échangeable, et sceaux vérifiés.
L'audit initial avait compté cinq divergences mémoire/JSON qui ont été
reconnues comme différences de sérialisation, non de calcul ; les deux
représentations canoniques ont ensuite été comparées exactement. Les
témoins et l'erratum de l'auditeur restent conservés séparément.
Archive indépendante R2 :
`8ad54f3614c86d4e36c56c935568953feb953a43db4960965969f7dc6e604b06`.

Aucune validation physique générale ni promotion de H8. Les résultats
techniques ne tranchent pas les questions scientifiques S91.
