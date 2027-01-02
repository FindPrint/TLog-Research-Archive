# Contre-audit indépendant S132-F, G et complément C

**59 420 assertions F, 8 684 assertions ciblées C, total 68 104.** Aucun changement de sources, monolithe ni publication.

## F : preuve mathématique et limites

Pour a_i,c_i>0, β_i>−1, le changement de variables z=t c_i |k_i|^{a_i} est bijectif sur le demi-axe positif et produit exactement le facteur (2/a_i)(tc_i)^{−(1+β_i)/a_i}Γ((1+β_i)/a_i). Multiplier les facteurs donne P_w(t)=C t^{−H_w}. Le domaine β_i>−1 est essentiel à l'intégrabilité près de k_i=0 et l'exponentielle garantit la queue. Cette identité suppose un spectre continu de tous k_i, le poids séparable et des coefficients homogènes. Si le support est coupé, un facteur gamma incomplet remplace la constante.

En posant H=Σ1/a_i, B=Σβ_i/a_i, H_w=H+B, le moment M_q(T)=∫₁ᵀt^q P_w(t)dt a seuil s=q+1−H_w=0. L'intégration donne C(expm1(s ln T)/s), avec limite C ln T. Pour q≥0 et gap positif κ dans E, P_w(t) devient e^{−κt}P_w(t); pour t≥1, t^{q−H_w}≤t^q, donc le moment à l'infini est borné par CΓ(q+1)/κ^{q+1}, fini. Cela ne modifie pas la puissance homogène du terme cinétique à gap négligé, mais le système complet à gap n'est plus invariant d'échelle. Ce fait interdit d'interpréter la frontière d'un continuum homogène comme garantie à support fini ou système massif.

Le changement d'échelle canonique gaussien en coordonnée de taux a facteur de volume b^H et champ b^{−(H−1)/2}, donc y_p=H−p(H−1)/2=−(p−2)(H−H_RG)/2. H_RG=p/(p−2). Le signe de T_RG et de H−H_RG est identique; celui du moment, avec la convention critique H−H_ret, est l'opposé de sa pente s. L'identité H_RG−H_ret=qmatch−q donne qmatch=2/(p−2)+B. Le protocole impose q≥0, pas tous les qmatch ne sont réalisables. Pour a=2 et β=0 :

| p | Référence D canonique | qmatch |
|---|---:|---:|
| 3 | 6 | 2 |
| 6 | 3 | 1/2 |
| 8 | 8/3 | 1/3 |

Pour p impair le comptage reste formel et l'étude d'une théorie physique stable exige son propre mécanisme; pour p>4, les termes d'ordre inférieur pertinents peuvent exiger un accord. La condition de coïncidence est algébrique, mais le **propagateur statique** responsable du RG et le **générateur dynamique** d'une réponse réelle ne sont pas automatiquement le même E(k). Leur homogénéité et leur relation doivent être établies indépendamment; le facteur d'échelle b en taux correspond à b^(1/a_j) sur une direction spatiale, pas au nombre de mesures. Aucune implication de criticité physique, dimension fractale ou logarithme du flot interactif.

Recalcul indépendant sur dénominateur commun rationalisé, 6000 signes, 1000 profils/couplages : 4420 mêmes signes, 1134 oppositions, 446 désaccord zéro/non-zéro; qmatch admissible 827 et négatif 173, tous chiffres reproduits. Quadrature alternative u=k^(1+β) sur [0,∞), sans troncature du log-rayon utilisée par l'auteur : 80 calculs chaleur max erreur relative 7.60×10⁻¹³; 180 moments intégrés en u=ln t max 4.45×10⁻¹⁶; 180 contrôles du gap avec borne analytique. Les chiffres des quadratures propres à l'auteur ne sont pas ceux du contre-auditeur; les deux méthodes satisfont la tolérance déclarée. Exactitude des sources scellées; aucune erreur bloquante trouvée.

## G : sources primaires et portée

Les cinq notices ont été relues indépendamment sur leurs pages d'éditeur/NTRL. Aucun fichier brut de données téléchargé, aucune substitution de séries synthétiques ou extraction numérique individuelle. L'accès au texte complet APS requiert une autorisation institutionnelle; les résumés suffisent seulement aux énoncés ci-dessous. Le document G respecte ces limites.

- [Salamon & Shang, PRL 44,879 (1980)](https://doi.org/10.1103/PhysRevLett.44.879) : le résumé confirme l'étude de la magnétisation uniforme FeCl₂ près du point tricritique et des écarts au modèle classique corrigés par une certaine forme logarithmique; d'autres relations de récursion approximatives n'y réussissent pas. Aucune mesure séparée D ni retour de moment q=1/2 qualifiée ici.
- [Gearhart & Zimmermann, PRB 19,2677 (1979)](https://doi.org/10.1103/PhysRevB.19.2677) : susceptibilité de concentration par pression osmotique différentielle à quatre fractions (0.594,0.644,0.680,0.706). Les pics aux deux fractions inférieures à x_t=.675 sont compatibles avec exposants proches de 0 à .2. Le résumé ne permet pas de départager log et faible puissance.
- [Sinha & Hoffer, PRL 50,515 (1983)](https://doi.org/10.1103/PhysRevLett.50.515) : dynamique de séparation des phases à 17 à 3 mK du point tricritique; ralentissement attendu en fonction de ε rapporté. Le modèle exact de temps/cadence et les séries ne sont pas accessibles dans le résumé; ne pas interpréter comme mesure de dimension ou prédiction indépendante de TLog.
- [Garcia & Chan, PRL 88,086101 (2002)](https://doi.org/10.1103/PhysRevLett.88.086101) : capacitance de films de mélange hélium sur cuivre en fonction température/concentration; épaississement interprété en force de Casimir critique répulsive à travers le point tricritique. Ce n'est pas une mesure du retour dissipatif de la même géométrie expérimentale.
- [Gearhart, rapport TID27646 (1977), NTRL](https://ntrl.ntis.gov/NTRL/dashboard/searchResults/titleDetail/TID27646.xhtml) : notice primaire 215 pages. Expérience de pression osmotique, quatre concentrations; ambiguïté explicitement signalée entre α=0 et valeurs faiblement positives. Le rapport et article ultérieur ont le même auteur et dispositif apparent; ne pas compter comme réplication indépendante. Aucun tableau brut qualifié.

Les résumés primaires établissent l'existence de mesures physiques de tricriticité, de divergence logarithmique possible et de ralentissement, **pas** un test conjoint de R=3, de qmatch, de TLog ni des estimateurs. La note G distingue correctement sources et validation. Le protocole souhaitable doit exiger mêmes conditions expérimentales, mesures statiques/dynamiques indépendantes sur le même système, hypothèses et réserve préfixées.

## C : contrôle complémentaire ciblé

Vérification explicite des centres du catalogue RG/SPEC par fractions indépendantes. Quatre paires inter-mécanismes ont exactement mêmes D,A,B,Q,S,O : les trois D=3.5/4/4.5 pour a=1,β=0,q=3, et D=4 pour a=2,β=0,q=1. H distingue chacune (−1/2 contre 0). Le stress H caché ajoutant .5 à la lecture RG détruit exactement cette séparation de centres, sans modifier R=4 ni la pente. Ce témoin est une égalité de **centres et de lois de lecture conditionnelles** du générateur de bruit, non une assertion d'égalité octet-à-octet des observations des mondes différents (nuisances indépendantes). Distinguer centre latent et valeur échantillonnée. Une mesure indépendante des amplitudes et de la non-linéarité est requise pour expliquer, et son contrat peut être faux.

Sur huit groupes ciblés (un par contexte/stress) et états d'alias + contrôles : 3 692 transitions U/L/K vérifiées en arithmétique rationnelle par produits croisés, 1040 décisions budget, 130 états politiques incomplets avec UNKNOWN et aucune réponse, 104 OBS sans réponse. L⊇K et U⊇L exacts. Cette vérification ne prétend pas refaire le programme de planification entier ni certifier une intervention réelle.

Scripts et JSON scellés dans ce dossier, aucun changement des sources.
