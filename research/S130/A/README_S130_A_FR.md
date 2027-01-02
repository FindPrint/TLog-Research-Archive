# S130-A — Quand peut-on prévoir une référence critique sans l'imposer à 4 ?

**Résultat conditionnel positif : deux voies de mesure séparées permettent de prédire et de vérifier la référence d'un modèle de retour multi-échelle.** En revanche la référence varie avec le transport, le moment interrogé et l'excitation. Aucune universalité physique de 4 et aucun changement de monolithe.

## 1. Déduction exacte, conditions

Considérons une densité radiale de modes k^{D−1} sur k∈[0,1], dispersion c k^a et poids d'excitation k^β, avec c,a>0, D+β>0. La dimension D est celle de la mesure de modes dans ce modèle continu, pas une dimension trouvée par projection de séries. Une réponse ponctuelle idéale est

P(t)=∫₀¹ k^{D+β−1} exp(−c t k^a) dk
    = Γ_incomplète(p,ct)/(a (ct)^p), p=(D+β)/a.

Avec q≥0, définissons J_q(T)=∫_T^{2T} t^q P(t)dt. Puisque Γ_incomplète(p,ct) tend vers Γ(p), on obtient J_q(T)∝T^s, s=q+1−p. Le coefficient de l'intervalle [1,2] est positif, y compris s=0 où apparaît ln2. Le moment cumulé ∫₁^T converge pour s<0, diverge logarithmiquement pour s=0 et en puissance pour s>0. Ainsi **R_q=(q+1)a−β**. Pour une échelle b>1, le TLog généralisé satisfait (D−R_q)ln b=−a s ln b. Cette identité explique une orientation opposée entre tension et pente du moment de retour, pas une étiquette universelle saturation/criticité/chaos.

Le 4 apparaît pour q=1, a=2 et β=0; q=1 avec a=1 ou 3 donne 2 ou 6. q=0 ou 2 change encore la frontière. C'est une dimension critique conditionnelle de moment de retour; ne pas la confondre avec la dimension critique supérieure d'une transition d'Ising, même si elles peuvent être égales numériquement.

**Support** : si la réponse instrumentale ne voit que k≥k_min>0, elle est dominée par une exponentielle et le moment est fini quel que soit D+β>0. Le seuil de l'intégrale infrarouge est alors inapplicable. Ce cas est crucial pour une mesure finie réelle.

Le banc nominal a c≥0,8, T≥128 et p≤12. La fraction de masse manquante à la borne supérieure est ≤ Q(12,102,4) = exp(−102,4) Σ_{j=0}^{11}102,4^j/j! = 1,228×10⁻³⁰. La monotonie en p suit de l'additivité de Gamma(shape,1), et la décroissance en borne est immédiate. L'erreur log asymptotique est au plus −ln(1−Q) <10⁻⁸, largement inférieure au bruit déclaré. La quadrature utilisée pour générer les observations est contrôlée séparément, non déduite de cette seule borne.

## 2. Mesures, indépendance et calibration

582 groupes distincts : DEV72, CAL36, HELD90, TRANSFER60, six stress54 chacun. 1 098 décisions groupe/question, 18 528 lectures log synthétiques. La dimension D, le taux de dispersion a et chaque réponse sont générés par le même modèle de vérité mais observés par des blocs séparés, erreurs indépendantes bornées à ±0,025 log et amplitudes nuisibles indépendantes; ce n'est ni une mesure réelle, ni une réplication indépendante d'une loi naturelle.

- G : huit lectures log-masse à quatre rayons, deux répétitions par rayon; D mesuré sans réponse.
- K : huit lectures log-taux aux mêmes rayons; a et amplitude de dispersion.
- Q : huit lectures de log-moment sur quatre shells temporels; cette mesure indépendante est **exclue des prédictions** sur HELD et TRANSFER.
- W : mesure indépendante optionnelle de huit log-gains, pour l'excitation β déclarée inconnue mais estimable. Le poids n'est jamais ajusté sur Q afin de ramener la réponse à 4.

Les intervalles de pente sont l'intersection de toutes les contraintes de paires, y compris les répétitions au même point. Ils sont équivalents à une régression affine avec erreur bornée et intercept nuisance libre. L'intersection est refusée si aucune droite n'est compatible; ce n'est pas une IC statistique universelle. Le produit/intervalles propage les bornes en D et a et β, et la référence n'est qu'énoncée sous le support déclaré. Le diagnostic croisé Q vérifie ensuite si les deux prédictions restent compatibles. Aucune pente Q n'est feature pour une prédiction hors échantillon.

L'estimation R_obs=D_estim+a_estim s_Q est une mesure diagnostic, pas une confirmation lorsqu'elle est utilisée sur le même lot. Sur DEV seulement, la méthode libre pooled apprend une référence unique et la méthode libre par a en apprend une par famille; le ratio libre estime R/a. Les coefficients restent gelés sur HELD puis sur les a nouveaux 1,5 et 2,5 (sans libre par famille). Les q=0,2 ont des blocs Q tirés séparément mais partagent G et K; ce sont des questions secondaires du même groupe, non trois réplications indépendantes.

Pour un budget de prédiction G+K=16 lectures, tous les comparateurs utilisent les mêmes données. G+K+Q=24 pour qualifier la cohérence, G+K+W=24 si mesurer l'excitation est nécessaire, 32 avec les deux. Il s'agit du nombre de lectures scalaires simulées, pas du coût en temps, instrumentation, acquisition ou intervention physique.

## 3. Résultats réservés, q=1

Le modèle conditionnel ne contient aucun coefficient libre ajusté sur Q. Le libre par famille donne R≈2,00128,3,99880,5,99921 sur DEV pour a=1,2,3. Le ratio libre DEV=1,99903. Le libre global R=2,69461, compromis de moindres carrés biaisé par les échelles; il ne représente pas une moyenne physique de dimensions.

| Modèle | MAE pente vs Q indépendant HELD | TRANSFER |
|---|---:|---:|
| R=2 | .781346 | .933292 |
| R=4 | .889913 | .531888 |
| R=6 | 1.668827 | 1.200576 |
| R libre global DEV | .815554 | .562742 |
| R libre par famille DEV | .006915 | non disponible |
| ratio R/a libre DEV | .009757 | .006839 |
| R=2a estimé par G/K | **.009566** | **.006831** |

Le score contre la pente latente connue du simulateur (contrôle complémentaire) est .007480 en HELD et .005407 en TRANSFER pour R=2a, versus .816171/.563149 avec libre global. Les résultats montrent que la **structure conditionnelle** est utile, pas qu'elle surpasse toujours une calibration par famille : le libre par famille fait mieux localement et le ratio appris est pratiquement équivalent. Une telle calibration peut également échouer sous changement d'excitation.

Toutes les 150 pentes vraies de géométrie, dispersion, réponse et prédiction, et toutes les références vraies sont incluses dans les intervalles au primaire HELD+TRANSFER. 72/90 signes certifiés sans erreur en HELD et 48/60 en TRANSFER, 30 abstentions correspondant au voisinage de la frontière. Avec q=0/2, chacun 150/150 couvert et aucun signe certifié erroné. Les q secondaires n'établissent pas indépendance des données G/K ni universalité de cette famille de modèles.

G1, G2 et G3 franchies suivant le protocole; G4 est descriptif. Les portes sont conditionnelles aux hypothèses exactes du simulateur et au bruit borné déclaré, pas un seuil de validation scientifique universelle.

## 4. Biais, refus, acquisition qui change la conclusion

| Stress q1, 54 groupes chacun | Couverture pente nominale | Certificats avant Q (erreurs vs formule sans coupure) | Compatible avec Q |
|---|---:|---:|---:|
| excitation β=.7 cachée | 0/54 | 36 (18) | 0/54 |
| excitation β=.7 mesurée W | 54/54 | 54 (0) | 54/54 |
| coupure connue .09 | refus 54/54 | 0 | 0/54 |
| coupure cachée .09 | 54/54 contre la formule contrefactuelle sans coupure | 36 (0 contre contrefactuel, voir ci-dessous) | 0/54 |
| gain géométrique caché +.35 ln k | 0/54 | 54 (18) | 0/54 |
| gain de réponse caché +.30 ln(T/128) | 54/54 | 36 (0) | 0/54 |

Dans la coupure cachée, les 18 signes positifs nominalement certifiés **sont faux comme conclusion de divergence asymptotique** : avec k_min>0 le moment est fini. Le tableau de résultats principal évalue les pentes contrefactuelles sans coupure explicitement nommées dans le protocole; le contrôle indépendant corrige l'interprétation de ces 18 certificats. Q donne une intersection vide sur les 54 cas de coupure (courbure du log shell), ce qui suffit à refuser le modèle simple; il n'identifie pas une cause physique à lui seul.

L'acquisition W restaure le support sous excitation connue à mesurer : MAE de pente vs Q .010066, contre .427424 si β est caché. W n'est pas un coefficient de souplesse libre, c'est une mesure indépendante du poids spectral; c'est un résultat conditionnel intéressant pour C8/C9/C10. Toutes les incompatibilités sélectionnées sont ici détectées après Q, mais cette détection n'est ni prospective ni universelle. Des biais corrélés peuvent laisser les deux voies compatibles: par exemple D+β constant donne exactement le même noyau de réponse; une calibration géométrique inconnue rend les deux D indiscernables. Même le signe physique ne peut être garanti sous gains de capteur arbitraires : sur un ensemble fini de shells, deux réponses positives différentes peuvent être égalisées par leur rapport (gain instrumental inconnu), et G peut de même être égalisée par une pente de gain inconnue. Cela impose un repère d'excitation, d'horloge et de mesure externe, non des seuils optimisés. Aucun calcul de retour seul ne sépare D et β.

Une garde logicielle secondaire `qualification.py` (après gel du banc primaire, sans modifier ses décisions) a testé 16 cas : support/coupure inconnus, bruit non qualifié, dispersion absente, excitation inconnue, mesures manquantes, contradiction, échelle constante, réponse incompatible, cas nominal. Les refus sont explicites; l'entrée primaire est un banc fermé, pas un API universel validé.

## 5. Reproductibilité et audit

Sous Python, NumPy, SciPy; run.py et analyze.py autonomes, aucune donnée ou source monolithe requise. Gel du protocole avant génération et gel des scripts primaire avant run. La première sérialisation d'analyze.py a rencontré un objet numpy.bool_ non sérialisable : **correction purement technique du convertisseur JSON**, aucun réajustement du modèle, des graines, des seuils ou des données. Source R0 gelée conservée dans le privé avec empreintes; R1 dans SOURCE_GEL.sha256. Le correctif ne concerne que la conversion de scalaires NumPy en scalaires natifs.

18 203 assertions indépendantes : reconstruction RNG, pentes et couvertures, 732 log-moments par quadrature adaptative indépendante (183 ensembles de quatre shells) avec erreur maximale 1,57×10⁻¹³, 558 optimisations linéaires, intervalles et scores, recalcul des calibrations DEV, trois alias exacts D+β. Les quatre sorties evidence/results/measured_response/audit et la garde secondaire sont reproduites à l'octet près sur un autre chemin. Les archives incluent les observations synthétiques et leurs manifestes; aucun transfert de données humaines. Aucune publication faite dans ce volet.

Exécution :

    python run.py --output evidence_rejeu.json
    python analyze.py --evidence evidence_rejeu.json --output results_rejeu.json
    python measured_response.py results_rejeu.json measured_response_rejeu.json
    python audit.py --evidence evidence_rejeu.json --results results_rejeu.json --output audit_rejeu.json
    python qualification.py evidence_rejeu.json qualification_rejeu.json

**Interprétation :** la règle R_q=(q+1)a−β est exacte dans le modèle continu déclaré. Le banc n'est pas une preuve indépendante qu'un système réel suit ce modèle; il montre comment le falsifier par deux mesures distinctes, sous résolution, support et excitation contrôlés. Une mesure physique indépendante de la dispersion, du poids spectral et de la réponse est la prochaine étape. La théorie originale et V3.6.4 restent intactes.
