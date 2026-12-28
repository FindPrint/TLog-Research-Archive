# S76-V — contre-audit indépendant (C6/C7/C8, géométrie et chaos apparent)

Les scripts de ce dossier sont un contrôle séparé des générateurs A–D, de leurs
scripts d'audit propres et du monolithe universel V3.2.5. Les résultats réservés
sont relus en lecture seule; aucun modèle n'est réentraîné sur HELD, aucun
critère n'est ajusté, aucun ancien fichier n'est modifié. Le compte de tests
logiciels ne constitue ni un nombre de groupes indépendants ni une preuve de
régime physique. Les sources des expériences restent séparées.

## C — association temporelle, alias symbolique et défi de calibration

**107 704 assertions réussies**, recomputation de toutes les 5 120 lignes à
partir des espaces de graines, sans importer le générateur C ni SciPy.
Le seuil de rejet K ≥ 39 sur 63 paires possède exactement la taille
`354757791313306637 / 9223372036854775808 = 0,0384629168048`.
Les rangs et puissances sont calculés avec des fractions rationnelles
indépendamment de scipy.stats.binom; chaque série de bits, score de calibration,
décision, refus, nombre, intervalle Wilson et cinq portes sont reproduits.
Les deux fichiers de rejeu sont exacts à l'octet. Le gel avant ouverture de la
réserve est vérifié localement; son exemplaire distant a été relu exactement
par le pilote avant GO au commit privé `6b23dbe0d88148df91794e9e945652a815f623cf`.

Le modèle déterministe idéal est le décalage binaire à cause de la projection
(A(x)=\lfloor 2x\rfloor) et d'un état uniforme; tout cylindre binaire de
longueur N a une mesure (2^{-N}). Le modèle stochastique de reset donne la
même loi pour A. Sous les deux observations appariées redondantes, buffered,
et shifted_context, 512/512 groupes D/R ont aussi exactement les mêmes bits
mesurés, challenge, qualifications et décisions. Aucune classification
de ces observations seules ne peut battre le risque équilibré de 1/2 en
population, sans hypothèse de provenance ou donnée complémentaire.

Sous capteur indépendant correctement déclaré, B lit le second chiffre,
qui coïncide avec A au temps suivant pour le modèle déterministe. Les
63 paires de comparaison utilisent des chiffres et erreurs indépendants
(disjoints pour les deux canaux). Pour les répétitions redondantes, les XOR de
bits consécutifs équitables sont également IID (conditionnellement au premier
bit, leur suite détermine bijectivement les autres bits); le témoin de petite
taille est énuméré indépendamment.

Le défi mesure un accord de B avec le bit imposé connu lors de 24 états de
calibration. Le budget déclaré 152 lectures = 128 lectures appariées
+ 24 réponses B est correct **dans ce contrat**. Il suppose les états et
bits imposés connus, et ne chiffre pas le coût matériel d'une intervention,
d'une horloge ou d'une référence externe. Aucun modèle n'est ajusté.

- C7+C8 correct : 493/512 groupes D détectés, 15/512 groupes R rejetés,
  couverture 493/512 dans les deux vérités; parmi les acceptés 15/493
  faux rejets (borne supérieure Wilson individuelle 0,04959).
- Défaut buffered visible lors du défi : 512/512 associations brutes
  sous R, 0/512 qualifications. Le refus ne signifie pas « absence ».
- Défaut shifted_context absent lors du défi : 493/512 faux rejets
  opérationnels sous R malgré la qualification locale. C8 n'est donc
  pas une garantie de provenance hors contexte.

Les portes G2/G5 sont des règles structurelles intégrées, G4 est un
contre-exemple *annoncé* et non un critère de performance. G1/G3 testent
le contrat idéal construit. C7 mesure l'association, non une preuve
de chaos déterministe; les résultats ne définissent pas un détecteur
universel. Le fichier `audit_C.json` conserve ces limites.

## D — dimension fractale idéale, support fini et taux d'expansion

**27 262 assertions réussies**. Toutes les partitions de 72 groupes sont
reconstruites à partir de graines fraîches, par comptage indépendant de mots de
bits, plutôt que par lecture du résumé. Vérifiés : 1 368 vues, 1 080 niveaux
de partition, 288 rapports tangents entiers, les 36 entrées effectives de la
batterie native et leurs cadences, les résumés, les huit portes et les cinq
rejeux exacts à l'octet. Le checkpoint pré-HELD local D est vérifié, SHA
`ed86bfd720e316918bd93f1e358a787be935569a9380c163a77615adca4810fc`.

Pour une mesure produit Cantor Bernoulli de probabilité p et k coordonnées :
D0 = k ln(2)/ln(3), D1 = k H(p)/ln(3), D2 = -k ln(p²+(1-p)²)/ln(3).
Ces valeurs de la mesure **idéale infinie** ne doivent pas être assimilées à
la dimension exacte du support atomique tronqué à 24 chiffres ni à la
dimension de leur projection scalaire de Takens. Les partitions finies
ont une limite de résolution; zéro collision rend D2 non estimable, et non
égal à zéro. Chaque partition de profondeur 1 à 5 est recalculée.

Le décalage ternaire T(x)=3x mod 1 conserve la mesure; T^q donne le
multiplicateur tangent 3^q par étape du nouvel opérateur. En suivant T
aux instants multiples de q, les mêmes états apparaissent: une mesure
temporelle sans horloge physique ne distingue pas ces deux scénarios.
Une variation de q change ici la cadence et la durée à n fixé, donc les
vues ne sont pas indépendantes. Les conditions q1/q4 sont aussi des copies
d'autres vues de la même trajectoire. L'identité conserve la mesure en
ensemble mais une trajectoire fixe n'échantillonne pas cette géométrie.

Le score d-r et les trois facteurs positifs de n induisent exactement
le même ordre au sein des paires de n fixé. Pour r=4, la concordance
q4>q1 est 0,50 (TwoNN) et 0,56944 (Levina–Bickel), sur 72 paires disponibles.
La référence géométrique idéale reste constante pendant ces différences de
taux. 0/8 portes descriptive/ingénierie réussies. L'absence de lecture de
l'expansion tangentielle par un estimateur géométrique n'est pas en elle-même
un défaut de cet estimateur, mais une falsification d'une interprétation
dynamique universelle de d. Aucun choix de référence post-Held.

## Rejouer les contre-audits

Avec Python 3.12 et NumPy 2.3.5, même arborescence S76 :
```sh
python s76/v/audit_c.py s76/c s76/v/audit_C_replay.json
python s76/v/audit_d.py s76/d s76/v/audit_D_replay.json
python s76/v/audit_ab.py a s76/a s76/v/audit_A_replay.json
python s76/v/audit_ab.py b s76/b s76/v/audit_B_replay.json
```
Les dossiers des campagnes contiennent les données calculées à partir
des modèles synthétiques, les gels et les fichiers réservés. Le fichier
`monolith.py` de référence est vérifié par son SHA et analysé par AST pour
le registre, jamais importé ou exécuté dans le contrôle de A/B/D.

## A — classes latentes connues, expansion finite et contamination

**7 264 assertions indépendantes réussies** sur les 29 champs conservés,
les 366 têtes Ridge (61 modes × 3 fenêtres × 2 cibles), et **70 272
probabilités** réservées. Les caractéristiques de base sont recomputées
à partir du préfixe effectivement observé; les masques C8 et les rangs
REF sont relus en support identique, les noms, indices, ordre des colonnes
et pseudo-familles sont vérifiés, ainsi que les conditions normales des
poids sur DEV (résidu maximal 1,75e-13). Aucun solveur d'ajustement n'est
appelé pendant ce contrôle; les probabilités sont recomputées avec les
coefficients déjà figés, écart absolu maximal 6,67e-16.

L'étiquette de chaos repose sur la règle du générateur idéal. Les
taux tangents de l'application skew, du polynôme de Chebyshev,
des rotations et de l'amplification singulière de la matrice non normale
sont reconstruits indépendamment des sorties du pipeline, notamment à
partir des graines pour les suites finies. Un exposant asymptotique idéal
positif n'établit pas qu'une orbite flottante de longueur finie possède
toutes les propriétés de cette carte mathématique. Le critère primaire
A porte sur une classe statique du générateur; seules les cibles
secondaires d'expansion portent sur les fenêtres futures.

Les quatre contrastes, 4 000 rééchantillonnages par groupe, 19 999
inversions de signe appariées et ajustements Holm sont recalculés
exactement. **0/4 portes**. C6+rang vs C6 signale un gain de Brier
0,0106295 mais l'intervalle [-0,002519; 0,024945] inclut zéro et Holm
vaut 0,2764. Ce n'est donc pas une confirmation de l'avantage des
rangs; les rangs ne sont pas des p-valeurs calibrées. À couverture
réalisée identique de 50% (48 vues sur 96 appariées par groupe), la
confiance a 1/48 erreurs et la qualification C8 11/48; cet exemple
falsifie un avantage automatique de C8. Les deux masques de sélection
sont déterminés par les sorties/qualité du lot réservé non étiqueté, et
restent fixes lors du bootstrap: pas de seuil prospectif déployé.

Le recalcul DEV déclaré par le banc est exact sans HELD; son reçu est
vérifié avec SHA du fit `3ebcdeec77e44fda2e7932323b11be3e8612f994e2f5c679e39338430ac6736d`.
Les reçus de rejeu de 6 groupes/36 batteries et de reproduction de
toutes les prédictions/du résumé sont cohérents. Ce contre-audit
n'exécute pas la batterie native; il audite les sorties sérialisées,
ordres, supports, provenance, caractéristiques simples, cibles,
gains et décisions indépendamment.

## B — phases futures construites et interactions factorielles

**80 943 assertions indépendantes réussies**, 177 modèles, 203 904
probabilités, écarts maximaux des prédictions recomputées 2,45e-15
et des résidus des conditions normales DEV 2,28e-12. Les 29 champs,
masques de disponibilité, 422 colonnes, pools de rang DEV/REF, pseudo-
partitions et leurs poids, ordres exacts et neuf orientations sont
conformes. Les 16 diagnostics de permutation de REF IID (199
permutations chacun) sont recalculés indépendamment; ce test ne
s'applique pas aux mélanges arbitraires ou à la qualité non qualifiée.

L'événement est planifié après le cutoff et sa phase d'expansion
au dernier slot de l'horizon est reconstruite à partir des graines.
Les rapports de retour de C1/C4 et les dérivées cumulées futures
sont rétablis indépendamment, pas estimés par les ancres. Le régime
expansif de la carte à l'instant cible n'est pas synonyme de dérivée
moyenne positive sur l'horizon ni de chaos asymptotique du processus
non stationnaire à commutation. Le précurseur de contrôle est lié au
programme d'événement par construction; succès éventuel ne vaudrait
pas découverte de rupture endogène. C7 utilise les REF propres sur
support déclaré comparable uniquement comme représentation de rang,
non une p-valeur.

**0/6** portes, avec six recalculs des statistiques par groupe,
des intervalles bootstrap, p-values de permutation et Holm.
C6 seule vs simple sur cible future C6: gain -0,085567
(IC [-0,146997; -0,030306]); pas de supériorité. À couverture
égale (32/64), les deux sélecteurs (confiance H8 et métrologie) font
19/32 erreurs exactement. L'écart de Brier est descriptif, non confirmé
(Holm 0,4899); les masques dépendent du lot non étiqueté et restent
fixes dans le rééchantillonnage.

Les 35 interactions de paires/triplets × 29 champs × 3 fenêtres
(3 045 familles de cellules de l'atlas) sont intégralement contrôlées,
y compris les contrastes de disponibilités, moyennes conditionnelles
aux champs estimables, catégories et pertes par axe/mode.
Les cellules conditionnelles à disponibilité ne sont pas des
contrastes de même population et peuvent être sélectionnées; aucun
seuil de significativité causale ou confirmatoire ne peut être inféré.

Le fit SHA `74076da2aa2fd3657768645898e1bf005607189705fe30ad87d27c56ab882530`
et les checkpoints locaux avant HELD sont conformes, le reçu DEV-only
exact et les huit replays de 24 batteries cohérents. Comme dans A,
le contre-audit des prédictions et des cibles est intégral mais les
mesures natives elles-mêmes sont reprises de leurs sorties archivées,
non recalculées en important le monolithe. Aucun modèle HELD réajusté.

## Verdict commun

Le résultat positif de C est une démonstration d'identifiabilité sous
contrat d'observation exactement défini et une réfutation de
l'applicabilité universelle du défi de calibration. Les bancs A, B
et D n'ouvrent aucune porte confirmatoire. La cohérence logicielle et
la reproductibilité des fichiers ne démontrent ni un nouveau seuil
universel 4, ni une classe physique exclusive, ni une supériorité de
la carte des familles. Les valeurs négatives et limitations sont
conservées; V3.2.5 reste intact.
