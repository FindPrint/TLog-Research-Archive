# S93-B — w comme vecteur de pondérations géométriques

## Conclusion

La pondération par géométrie non supervisée améliore localement la régression logistique sur les flux complémentaires, mais elle ne franchit aucune des deux portes primaires. La calibration des fausses alertes échoue. Le comparateur simple est nettement meilleur dans la configuration complémentaire, et aucune pondération testée n'améliore ExtraTrees. **Ne pas intégrer une pondération générale dans le monolithe.** Conserver éventuellement ce vecteur expérimental comme information métrologique indépendante de la définition de T_log, sans fusion des ancres.

## Protocole et périmètre

- V3.4.0 gelée (SHA-256 e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e) ; API effective s57_qualified_battery, backend F3, 96 points par fenêtre, axe temporel déclaré simulé.
- 64 mondes DEV (AR et variance), 64 CAL (mêmes familles, mondes indépendants), 96 HELD (non-linéarité bornée et oscillateur, nouvelles familles, mondes indépendants), moitié positifs. Un événement signifie le changement de paramètre simulé, et non une phase physique certifiée. Certains mondes contiennent une modification purement instrumentale du gain/niveau, plus forte en HELD ; le capteur complémentaire est plus bruité en HELD. La première mesure est appariée entre les deux panneaux. Chaque décision utilise deux flux, chacun doté de deux fenêtres de 96 échantillons (384 points d'acquisition).
- Deux panneaux : RED (copie affine positive ou négative et décalée du premier flux, non indépendante) ; COMP (second signal issu d'une autre réalisation bruitée du mécanisme, plus sensible au changement). Comparaison à budget égal, information physique indépendante seulement dans le modèle générateur COMP.
- 1 344 batteries (6 par monde) et 38 976 résultats de champs. 36 322 disponibles numériques, 1 344 catégoriels, 1 310 non estimables. Les 29 identités et statuts originaux de chaque fenêtre sont préservés dans les JSON. Les modèles reçoivent valeurs pré/post, différences signées, indicatrices catégorielles et masques. Les échelles et l'imputation sont calculées sur DEV seulement, les voies simples et les masques ne sont pas pondérés. Aucun moyennage interprété comme dimension.
- Vecteurs de poids non supervisés calculés sur DEV : poids positifs inverse racine du degré de redondance absolue par corrélation, même calcul restreint aux familles H8 C2/C3/C5/C6, rang effectif spectral par flux, produit H8 × rang, et première composante géométrique (carré de la charge, invariant au signe). C1/C4 historiques H8 demandent des mesures additionnelles déclarées et ne sont pas inventés ici ; C7/C8 restent des qualifications transversales. Les 12 placebos permutent les poids de géométrie dans chaque bloc flux/famille, même ensemble de poids. La corrélation médiane entre deux flux est symétrique : elle donne des poids identiques, donc exactement 1 après normalisation RMS. Ce contrôle ne peut distinguer l'original de la copie.
- Comparateurs : SIMPLE (moyenne, log-écart-type, autocorrélation lag1, variation absolue et log-puissance, différences avant/après), MASK seul, toutes valeurs + SIMPLE + MASK sans pondération, géométries précitées. LR (L2 C=1) et ExtraTrees (128 arbres, feuilles min 4).
- Porte primaire : gain géométrie LR vs EQUAL >=0,01 et IC95 bootstrap apparié (10 000 mondes) strictement positif dans les deux panneaux ; porte C7 : seuil figé par rang CAL négatif, strict >, taux faux <=5 %, borne supérieure Wilson95<=10 %, sensibilité>=50 % dans les deux panneaux. Aucune correction de multiplicité destinée aux analyses secondaires : elles restent descriptives.
- Gel local R0 DEV/CAL ; R1 ajoute avant toute génération HELD les poids de rang effectif par flux (R0 archivé, portes inchangées). Le manifeste PREHELD inclut données DEV/CAL, code, protocole et calibres/poids. Les paramètres ne sont pas ajustés sur HELD ; gel local seulement, pas de dépôt distant pré-HELD vérifié pour ce volet. Ce n'est donc pas un préenregistrement externe confirmatoire.

## Résultats HELD (Brier, inférieur préférable)

| Variante | RED LR | COMP LR | RED ET | COMP ET |
|---|---:|---:|---:|---:|
| Simple | 0,252262 | 0,128227 | 0,228256 | 0,176587 |
| Masques | 0,246245 | 0,246006 | 0,250000 | 0,246889 |
| Égal | 0,328162 | 0,242142 | 0,218611 | 0,188457 |
| Géométrie globale | 0,320559 | 0,214925 | 0,218611 | 0,188457 |
| Géométrie H8 | 0,331800 | 0,223560 | 0,218611 | 0,188457 |
| Géométrie flux symétrique | 0,328162 | 0,242142 | 0,218611 | 0,188457 |
| Rang effectif flux | 0,328101 | 0,244594 | 0,218611 | 0,188457 |
| H8 × rang | 0,331827 | 0,223657 | 0,218611 | 0,188457 |
| Charge PC1 | 0,308357 | 0,254044 | 0,218611 | 0,188457 |

La géométrie globale LR réduit le Brier de 0,007603 dans RED (IC95 [−0,01031 ; 0,02583]) et de 0,027217 dans COMP (IC95 [0,01056 ; 0,04463]). Quatre sur douze permutations des poids font aussi bien ou mieux en RED, zéro en COMP ; ce dernier résultat n'est pas une p-valeur confirmatoire. Le meilleur comparateur SIMPLE COMP reste préférable (0,128227). Les résultats des deux modèles ne constituent pas deux réplications indépendantes (mêmes mondes). Les prédictions ET sont identiques à l'égalité des poids pour toutes les pondérations, y compris placebos : le changement d'échelle positif ne modifie pas l'ordre des valeurs, utilisé par les arbres.

La géométrie DEV caractérise bien la redondance sensorielle : corrélation absolue médiane 1 en RED, 0,10669 en COMP. Rangs effectifs par flux RED 24,884/24,747 et COMP 24,884/19,038 ; ceci ne démontre pas la précision métrologique du flux. Le flux complémentaire plus sensible a même un rang effectif inférieur. Les poids d'entropie du spectre favorisent la diversité des caractéristiques, pas par définition la qualité de mesure. Le PCA décrit une direction de variation dominante sans vérité physique implicite, même si le carré supprime l'ambiguïté de signe.

## C7/C8

C7 : LR géométrie RED 6/48 faux et 13/48 vrais ; COMP 9/48 faux et 23/48 vrais. Aucune des deux portes primaires. La calibration par témoins négatifs DEV/CAL ne transfère pas automatiquement à un mécanisme nouveau. Cette C7 n'est pas un test complet de familles IAAFT et ne prouve ni causalité ni transition physique. C8 : les 96 copies affines HELD sont reconnues, aucune fausse duplication sur 96 flux complémentaires ; quatre stress vérifiés (NaN, constante, changement affine de signe/échelle/niveau, indépendant non affine). Ce sont des contrôles explicites et ne garantissent pas la détection des dépendances cachées.

## Interprétation mathématique

Écrire directement w*T_log avec w constant positif ne change pas son signe, son zéro ou son classement ; les scores sont redondants. Ici w multiplie séparément chaque coordonnée descriptive, jamais les ancres moyennées. Pour LR, apprendre sur w_i*x_i avec pénalisation L2 revient à apprendre sur x_i avec pénalité anisotrope proportionnelle à beta_i²/w_i². Un gain éventuel reflète une géométrie/regularisation mieux adaptée, pas de l'information indépendante générée. Une copie exacte répétée peut être compensée par des poids 1/racine(k) avant normalisation, mais une corrélation empirique n'établit pas une identité de source ou une absence d'information conditionnelle. Aucune définition universelle de w ne ressort de ces bancs.

## Rejeu

Dans un dossier contenant les fichiers S93-B et le monolithe gelé au niveau parent, fixer OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1. Exécuter python run.py replay --workers 1. Ce rejeu vérifie les empreintes pré-HELD, reproduit intégralement toutes les comparaisons de modèles, les poids, scores, seuils, prédictions et portes à partir des données archivées, et recalcule exactement les six mondes témoins (2 par partition) à partir des graines et des primitives F3. Il ne recalcule pas les 224 mondes intégralement lors de ce rejeu ciblé. La commande preheld régénère DEV/CAL selon le protocole R1 ; puis held génère HELD et produit les résultats.
