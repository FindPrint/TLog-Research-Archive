# Contre-audit indépendant de S124-B et du contre-exemple exact S124

**Résultat : 34 205 assertions réussies, aucun défaut bloquant des portes primaires ou de l'identité mathématique.** Les réserves ci-dessous restreignent certaines interprétations, sans invalider les sorties primaires publiées. Aucune source S124-B, aucun noyau, aucune preuve d'origine modifiés.

## S124-B

- Gel et empreinte du protocole vérifiés. 64 groupes (32 DEV/32 HELD), chacun à trois mondes équilibrés ; 24 groupes d'apprentissage et huit de CAL, groupes disjoints. 12 groupes HELD répondent exactement au masque confirmatoire q>0 et nominal/rotation déclarée.
- Alias brut vérifié sur les 64 groupes et sur les 29 champs ; 16 groupes q=0 comportent en plus les trois acquisitions intégralement identiques. Pour trois labels équilibrés et les mêmes probabilités, la perte de Brier multiclasse non divisée par trois ne peut être inférieure à 2/3 ; les 944 triplets testés respectent l'égalité des prédictions et cette borne.
- 306 appels représentatifs à S57 F3, soit 8 874 champs, ont été recalculés sur des groupes couvrant les différents contextes, axes et fenêtres ; valeurs, statuts et unités concordent exactement.
- Les 106 jeux de probabilités des 53 variantes/modèles, 424 scores de contexte, six intervalles bootstrap Bonferroni et trois portes conjointes sont reproduits. Douze modèles indépendamment reconstruits (ALL_BASE, ALL29_SIGNED, IND_FisherInfo, LR/ET, CAL et HELD) reproduisent les scores et les six tableaux HELD. Les deux sélections CAL nomment IND_FisherInfo, sans consulter HELD pour le choix.
- Une seule porte conjointe passe : RAW_BASE→ALL_BASE. Les ajouts des 29 champs et des profils signés n'apportent pas de gain conjoint démontré. La meilleure information provient donc ici de l'acquisition des repères, non d'une supériorité démontrée du moteur.
- Rejeu complet des mesures à l'octet près vérifié par comparaison de fichiers. Le propre audit B est distinct de celui-ci.

### Réserves explicites

1. Le gel annonce « seuil 1/e du pic », mais le code utilise le premier échantillon après t=12, comparé à la moyenne des douze premiers ticks. Nous avons reproduit exactement les **3 024** diagnostics de retour et comparé au temps depuis le maximum positif ultérieur : **1 647/3 024 diffèrent**. Ce témoin exploratoire quantifie l'écart de définition ; ne pas remplacer les chiffres archivés, ni appeler ce diagnostic une mesure générale de relaxation. Le rapport final S124-B divulgue déjà cette divergence.
2. Rotation déclarée : les coordonnées sont transformées puis exactement inversées avant les mesures ; il s'agit d'un contrôle de restitution d'un repère connu et non d'une qualification contre une rotation inconnue. Le rapport B le signale.
3. La réponse de CTRL est construite avec un témoin apparié ayant le même fond latent et un nouveau bruit de marqueur. La direction d et la famille temporelle du stimulus sont fournies par le protocole ; c'est une condition expérimentale favorable, pas une mesure auxiliaire indépendante dans le monde réel. Le temps de retour covarie avec le type de fond, empêchant leur séparation dans cette expérience.
4. Seuls huit groupes DEV q=0 fournissent le seuil maximal, malgré 24 lignes aliasées ; l'intervalle bootstrap des 12 groupes primaires est un diagnostic nominal, pas une garantie universelle de couverture. La campagne ne prouve ni une transition critique (pulse simulé) ni une causalité.
5. Les archives publiques et privées B sont identiques et contiennent un dossier nommé private/ avec des simulations/rejeux générés, pas des données individuelles ou tierces. Le nom désigne ici un emplacement de travail, pas une donnée empirique confidentielle ; éviter une confusion de lecture. Les deux CRC, 26 empreintes de l'archive et 16 empreintes publiques sont conformes.

## Contre-exemple mathématique root

Nous avons indépendamment énuméré 45 groupes, 225 mondes de décomposition et 33 valeurs a, sur une grille plus large et différente. La loi de (X,R) demeure identique pour chaque λ. Les calculs rationnels confirment :

- E[(X−aR−S_λ)²]=(a−λ)²E[R²] ;
- pour X et R centrés, l'optimum de variance du résidu est Cov(X,R)/Var(R). Dans le cas général sans centrage ni intercept et pour un critère de second moment, le coefficient est E[XR]/E[R²] ; cette nuance ne modifie pas les exemples qui sont centrés ;
- sur λ∈[0,1], le minimax est a=1/2 et le risque E[R²]/4, tandis que le minimiseur du résidu diffère du minimax dans 36/45 groupes ;
- une déclaration erronée λ=0 lorsque λ=1 donne à tort un risque annoncé nul tandis que l'erreur réelle est E[R²].

L'identité exacte reste conditionnelle à ce modèle additif et à la perte quadratique ; le milieu d'un intervalle n'est ni une estimation non supervisée de λ ni la moyenne des ancres. Il ne résout pas l'identifiabilité lorsque toutes les vues dérivent des mêmes X et R.

## Reproduction du contre-audit

Depuis la racine du travail, avec les fichiers synthétiques d'archive et le noyau gelé :
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python s124/root/review_AB/review.py --root s124/root --core s120/A/TLog_V3_6_1_Universel_Candidate.py --output review_rejeu.json
cmp s124/root/review_AB/results.json review_rejeu.json
python s124/root/review_AB/verify_archives.py --root s124/root --output archive_rejeu.json
```

Aucune donnée individuelle, aucune contribution de physique réelle. Les résultats sont conditionnels aux scénarios simulés ; ne pas les utiliser pour affirmer un régime physique ni valider l'universalité de la référence 4.
