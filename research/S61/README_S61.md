# F25-S61 — Sécurité numérique et contrat prospectif

## Décision technique (candidate)
Le socle V3.2.2 est préservé à l'octet près; V3.2.3 intègre uniquement les correctifs logiciels de séparation stable et de contrat prospectif isolés puis évalués. Aucun seuil de théorie, aucune classe C1–C4, aucune définition du registre des 29 champs et aucun texte original ne sont modifiés. Les études d'information intra-niveau et du couplage physique restent séparées. Les correctifs ne constituent pas une nouvelle méthode de détection physiquement validée.

| Indicateur | V3.2.2 | V3.2.3 |
|---|---:|---:|
| Octets | 725 797 | 758 817 |
| Lignes | 19 475 | 20 409 |
| Sections scellées | 18 | 19 |
| Autotests actifs | 132/132 | 144/144 |

V3.2.3 SHA-256 **9ec18a92d349564de3065a18d0adb519c89044d1452d3119454abc12249e35f3**. Vérification des 19 sections et du sceau canonique complète; reconstruction séparée à l'octet identique, Black25.1 outil de développement externe, aucune dépendance runtime ajoutée. Les 15 définitions ajoutées et 12 modifiées sont inventoriées; zéro suppression, AST des deux théories et des registres identique. Les deux textes sont également byte-identiques par CLI indépendant. Le fichier historique parent reste valide, avec son propre SHA. Les résultats de recherche ne sont pas incorporés.

## A — Séparation signée stable : défaut numérique corrigé, pas preuve de puissance
La quantité native historique est la différence des moyennes divisée par sqrt((v1+v2)/2), pas nécessairement le Cohen-d pooled canonique pour tailles inégales. Cette convention est préservée. Le test S60 a montré l'annulation des carrés non centrés sous forte translation et la sélection d'un faux seuil; le nouveau test reproduit le problème et il disparaît sous le moteur corrigé. L'arbre fusionne poids, moments centraux et moyennes compensées en float64; le dénominateur de correction fiabilité est positif via produits de poids et non une soustraction catastrophique.

- 64 groupes HELD, **331 776 cellules** : erreur normalisée maximale 1,819e−13 contre oracle Decimal80 sur les valeurs flottantes reçues, aucun signe matériel discordant, faux zéro, statut discordant. Référence stable deux-pass max9,052e−13. Aucun bit perdu au niveau de l'instrument n'est inventé.
- 1 728 profils globaux exhaustifs, Monte Carlo et locaux : même coupure que la référence stable, écart maximal normalisé 1,57e−15, détail égal au profil. Sur 72 multi-axes scalar/batch, calcul identique; score et variance sont comparés dans leur convention propre.
- 36 véritables appels axes observés/nuls dont 27 évaluables ×7 nuls =189; neuf refus conservés, aucun nul effectué pour ces neuf cas. Les traces de l'algorithme et statuts sont distinctes du calcul de p.
- Sur cas ordinaires, 144/144 choix globaux et 288/288 locaux identiques aux historiques. Pour offsets 1e8 et 1e12, les changements de score sont attendus et corrigent précisément l'ancien défaut.
- À n=3 000, accélération par rapport à la référence **stable deux-pass** : 18,71–21,46× global et 7,75–10,94× local. L'ancien calcul instable reste plus rapide; aucune prétention d'accélérer par rapport à une méthode erronée.
- Rejeu 9/9 fichiers à l'octet près, autotest d'intégration 8/8. Les statuts vrai zéro, plancher régularisé, poids/support insuffisant, dénominateur trop petit et résolution déclarée sont distingués. La politique historique d'agrégation des sentinelles zéro reste inchangée et explicitement visible. Le seuil 1e−12 demeure une limite absolue. Ne pas assimiler une sentinelle à une mesure physique.

La correction est **numérique et contractuelle**. Une modification de la politique d'exclusion des sentinelles, du floor ou du nul serait une nouvelle décision scientifique qui demanderait sa propre calibration.

## B — Support prospectif et variantes Theiler
16 conditions n=40 à 1 024 sur deux backends, **214/214 contrôles** +4/4 autotests, 464 valeurs historiques sur ces conditions à l'identique; 48 transformations de suffixes testées invariantes lorsqu'un cutoff est déclaré. F1/F2/F3 directes sur préfixe avec même configuration sont exactes entre appels. Le cutoff est un compte exclusif de slots : sélectionner avant conversion numérique, estimation du délai, normalisation, embedding et sous-échantillonnage. L'horloge et l'ordre sont déclarés, non vérifiés physiquement. Une syntaxe JSON invalide dans le fichier entier demeure refusée, même si le suffixe numérique ne pénètre pas le calcul. La sortie du préfixe n'expose pas la longueur future. Le mode sans cutoff est rétrospectif.

Theiler : exclusion configurable en slots ou durée d'une horloge déclarée; durée divisée par dt par calcul rationnel, sans arrondi de seuil arbitraire. F3 utilise déjà une petite exclusion par défaut. Les variantes TwoNN, LevinaBickel, SampleEn, MaxLyapunov restent séparées de la batterie historique, et ne sont jamais injectées dans les verdicts ou nuls F1/F2/F3. Une valeur de support interne non exporté demeure non déclarée (aucune invention d'effectif indépendant). Rejeu initial complet à l'octet près. Pas de qualification universelle de Theiler, ni preuve de causalité physique.

## V — Audit indépendant sur le candidat intégré exact
- 14/14 configurations ordinaires et adversariales (pondération, translations dyadiques 2^30 /2^40, changements d'échelle, signe négatif) : erreurs directes/global/local <=4,44e−16; coupure 44 comme oracle. L'amplitude 2^-500 reste limitée par floor historique, explicitement hors réussite.
- 26 batteries historiques, 754 objets qualifiés (y compris métadonnées et statuts des champs) exactement identiques. F1/F2 différences de version uniquement, F3/alias, lacunes, multi-flux, qualification exactes; deux textes théoriques exacts.
- 20 appels observés/nuls d'axe, mêmes détecteurs et paramètres hors graines/détail; p empirique .1 exact. 8 variantes prospectives valides gardent les 29 champs; suffixes poison, NaN, objet non convertible invariants, entrée sélectionnée lacunaire/non finie refusée; alias/JSON dupliqué refusés.
- Trois positions secondaires topk changent dans un cas d'ex æquo, oracle confirme l'égalité des scores; pas une nouvelle coupure principale, pas de fausse parité à l'octet. L'anomalie historique du comptage des paires Theiler de D2 F3 (25/48 configurations) est reproduite et **pas corrigée dans S61**. Une modification ultérieure devra définir correctement les indices après sous-échantillonnage et vérifier le modèle nul. Les 15 preuves manifestées et le rapport complet restent accessibles.

## C — Perte et récupération d'information intra-niveau
720 groupes, 10 familles, 96 observations/groupe, 400 TRAIN/CAL et 320 HELD, 294 modèles, 94 080 probabilités. Les 64 témoins exact-centred ont des moyennes par niveau toutes nulles; aucun algorithme de cette seule représentation ne distingue les 32 contrôles des 32 changements de variance. VAR alerte 32/32 et localise exploratoirement 28/32; mais alerte sur 18/32 et 20/32 dérives lisses de variance selon modèle. C'est une preuve que l'agrégation peut détruire l'information, pas une preuve d'un détecteur général.

Comparateur SIMPLE→+29 : Logistic Brier 0,20487→0,20497; ExtraTrees 0,19608→0,19086 (gain IC [-0,000011; 0,010545], Holm 0,05197). Aucun critère d'adoption global. 0/73 add/drop/classes Holm significatifs par modèle; pseudo-C4 au moins aussi bonnes 18/32 et5/32. La duplication des mêmes acquisitions sans information indépendante change 6/32 et2/32 décisions et jusqu'à 0,89327/0,21110 de probabilité. D2 indisponible dans 304/320 groupes, SpectralDimension dans 318/320; pas imputés en zéro physique. L'audit de 32 paires observationnelles identiques confirme que la source physique et l'effet instrumental peuvent être indistinguables sans une intervention ou mesure indépendante. 5738 assertions, deux groupes rejoués exactement, 294 modèles et prédictions reproduits à l'octet; notes d'interruption et correction bool JSON avant score conservées. **Aucune intégration de nouveaux champs ou classes.**

## D — Couplage physique indépendant à nouvelles tailles
16 groupes HELD, 3D/4D L20/L24, quatre groupes indépendants par condition, deux chaînes de référence et une chaîne indépendante de mesures. Les 16 références g_R sont résolues, les masses z sont appariées. 128 batteries, 180 ajustements et 11 520 prédictions. 368 assertions de mesures et traces, 4/4 parités sampler, 8/8 parités batteries, 2/2 rejeux complets et 8/8 refits exacts.

À 4D, z=2,029→2,016 ; g_R=9,8796→10,0733. Pente log +0,1065, IC95 [−0,5694; +0,7927]. À 3D, g_R=9,0927→9,1202 ; pente +0,0166, IC [−0,2412; +0,2889]. Le contraste entre dimensions n'est pas confirmé. La baisse observée en S60 ne se reproduit pas sur ces nouvelles tailles; aucun verdict asymptotique. Sur ces deux tailles réservées, l'ajustement descriptif S60 constant donne MAE 1,8278, inverse-log 0,8329 et puissance libre 0,5253. Aucun gain spécifique au logarithme démontré. Le comparateur physique seul surpasse les enrichissements par 29 champs et T4 (ET MAE 1,5246→1,8769 pour +29; les deux familles de modèles échouent aux portes). 0/4 critères prédictifs. Voir rapport détaillé D pour les variations de n, w, références, et la définition des couplages.

La condition canonique de marginalité dépend de l'interaction : D=3 pour phi6, D=4 pour phi4, D=6 pour phi3, sous hypothèses propres à ces modèles. Seul Ising 3D/4D est simulé ici. Ne pas confondre D et dimension effective d. Aucun nouveau régime physique, aucune preuve universelle de 4.

## Suite
S62 poursuit, sur protocoles distincts, le comptage des paires D2/Theiler après réduction du support, la qualification du plancher absolu et la discrimination rupture/variance/dérive. Une nouvelle étude physique examinera l'identifiabilité du flot, sans transformer les données S61 en réserve indépendante. L'outil et les recherches restent séparés.
