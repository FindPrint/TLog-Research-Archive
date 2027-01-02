# S117-G — Monte-Carlo observationnel et causal : l'identifiabilité avant l'estimation

Ce banc est **exclusivement synthétique**. Il étudie ce que les données permettent de distinguer, ce qu'une intervention randomisée permet en plus et ce qu'elle ne garantit pas. Il ne produit aucune nouvelle preuve causale dans les données FRAP, Ising ou autres systèmes réels. Le protocole a été fixé avant calcul (graine PCG64 1170701, 256 répétitions par cellule, 3 coefficients × 3 tailles, soit 2 304 répétitions et 11 520 vérifications structurelles). Les comparaisons utilisent les mêmes réalisations exogènes pour garantir des contrastes appariés dans le simulateur.

## 1. Trois modèles, mêmes observations, effets causaux différents

Pour X,V indépendants N(0,1), posons Y = ρX + √(1−ρ²)V. Cette loi est compatible avec trois modèles structurels distincts :

- **Direct** : X agit sur Y, effet unitaire ρ.
- **Inverse** : Y agit sur X ; la réécriture X = ρY + √(1−ρ²)U′ conserve la loi jointe et donne un effet de do(X) sur Y nul.
- **Confondant** : un L latent agit sur X et Y avec deux bruits distincts. Le couplage gaussien conditionnel explicite du protocole construit des tableaux observationnels exactement identiques à la précision machine, sans effet de X sur Y.

L'identité a été vérifiée pour les 2 304 répétitions : écart maximal 8,88×10⁻¹⁶. Les différences de résultats observationnels entre ces modèles seraient donc artificielles, pas des informations nouvelles. Les pentes calculées sont les mêmes, quel que soit le mécanisme réel du système. Les interventions modifient seulement l'équation structurelle de X, avec une attribution randomisée indépendante pour l'estimation réalisable et des paires contrefactuelles connues uniquement dans la simulation.

Exemple préfixé ρ=0,5 et n=1 024, 256 répétitions :

| Lecture | Effet vrai | Estimation moyenne | IC95 excluant zéro |
|---|---:|---:|---:|
| Observation, mécanisme direct | 0,5 | 0,5003 | 256/256 |
| Observation lue causalement, modèle inverse | 0 | 0,5003 | 256/256 |
| Observation lue causalement, confondant caché | 0 | 0,5003 | 256/256 |
| Intervention randomisée, direct | 0,5 | 0,4972 | 256/256 |
| Intervention randomisée, inverse/confondant | 0 | −0,0035 | 16/256 |

Dans les deux modèles nuls, l'IC de pente observationnelle n'est pas un IC valide pour l'effet causal. Les 256/256 rejets ne constituent pas une forte preuve causale : la cible estimée n'est pas l'effet recherché. Les IC binomiaux de Clopper-Pearson des fréquences Monte-Carlo sont rapportés dans le JSON pour chaque cellule et chaque comparaison ; ils ne sont pas des probabilités de mécanisme. Les différences appariées du simulateur identifient l'effet exact à 2,22×10⁻¹⁶ près, mais ces paires contrefactuelles ne sont pas automatiquement accessibles dans des expériences réelles.

## 2. Même intervention observée, effet physique latent différent

Soit un mécanisme physique Y=ρX+V, observation O=Y, et un mécanisme instrumental Y=V, O=Y+ρX. Pour les mêmes valeurs de X,V les deux O sont strictement identiques, aussi bien avant qu'après randomisation de X. Les 2 304 témoins le vérifient à l'octet des tableaux. Avec ρ=.5, n=1024, l'effet randomisé mesuré dans les deux mondes vaut 0,4967, tandis que l'effet latent dans le monde instrumental est −0,0033 (vrai 0).

L'action distincte sur le gain instrumental (do(gain=0)) laisse le système physique inchangé, mais retire la contribution ρX du signal dans le modèle instrumental. Cela sépare les deux hypothèses déclarées. Il ne s'agit pas de modifier artificiellement les données pour améliorer une métrique. Le témoin exige une intervention sur le processus de mesure lui-même, indépendamment de la perturbation du système, et sa plausibilité doit être établie par C8 dans chaque cas réel.

## 3. Contrôles de causalité : collisionneur et médiation

- X et Z indépendants, M=X+Z+E : conditionner sur le collisionneur M crée un coefficient de population −0,5, alors que l'effet de X sur Z est nul. Avec ρ=.5, n=1024, estimation moyenne −0,4988 et IC excluant zéro 256/256 ; sous randomisation, +0,0019, 16/256 exclusions de zéro. Une association conditionnelle plus forte ne démontre pas une cause.
- M=ρX+E, Y=0,75M+0,2X+Q : effet total 0,2+0,75ρ ; effet direct contrôlé 0,2. À ρ=.5, l'effet total randomisé estimé vaut 0,5762 (vrai 0,575), l'effet conditionné vaut 0,2034 (vrai effet direct 0,2). Réinterpréter ce dernier comme effet total donne des IC couvrant l'effet total dans 0/256 cas.

Les contrôles négatifs et la médiation confirment qu'il faut déclarer **quelle question** est posée. Un même ensemble de mesures peut identifier une relation totale mais pas directe ; une intervention peut identifier l'effet mesuré mais pas physique latent. Les estimateurs de complexité peuvent décrire des différences, mais ne contournent pas une identité des distributions observationnelles.

## 4. Démonstration sur le catalogue conditionnel S117-E

Le script séparé `catalog_demo.py` prépare quatre hypothèses exactes (direct, inverse, confondant, instrumental), quatre questions nommées (mécanisme, effet observable de do(X), effet physique latent, effet du capteur), et trois coordonnées explicitement déclarées. On utilise la valeur analytique ρ=0,5 ; aucune mesure expérimentale ni incertitude calibrée n'est inventée. Les dates 10, 20, 30 sont des coupures abstraites de disponibilité, pas des seuils temporels physiques.

| Support disponible | Hypothèses retenues | Conclusion conditionnelle |
|---|---|---|
| Observation seule, pente 0,5 | direct, caché, instrumental, inverse | Mécanisme et effet causal ambigus |
| Intervention sur X, effet observable 0,5 | direct, instrumental | Effet observable identifié au catalogue ; effet latent indéterminé |
| Intervention de calibration du capteur, retrait 0 | direct | Singleton conditionnel, non certifié |

Le monolithe candidat V3.6.0 (empreinte exacte dans `catalog_result.json`) produit lui-même ces ensembles, en gardant la qualification physique `NOT_ESTABLISHED`. Le menu d'acquisition par coordonnées est analysé sans lancer une intervention réelle. Le Monte-Carlo de catalogue à 1 tirage choisit seulement « direct » : manquerait donc 3/4 hypothèses compatibles observationnelles et 1/2 après intervention sur X. **Le catalogue exact les conserve** ; le tirage n'est ni une probabilité, ni une règle d'élimination.

Ce volet diffère du Monte-Carlo statistique des 2 304 expériences : l'un mesure la variabilité des estimations sous les SCM déclarés, l'autre audite la couverture d'un sous-ensemble de catalogue (sans interprétation probabiliste). Le premier peut être causal ou observationnel selon l'estimand ; le second ne devient pas un test causal simplement en échantillonnant des hypothèses.

## 5. Reproduction et portée

Le protocole synthétique est figé avant les résultats ; `python run.py --output replay.json` reproduit exactement `result.json`. Le catalogue de démonstration `python catalog_demo.py --candidate TLog_V3_6_0_Universel_Candidate.py --output replay_catalog.json --request-output replay_request.json` reproduit exactement les deux JSON correspondants avec l'empreinte candidate déclarée. Le premier essai a refusé le littéral décimal non conforme « .5 » ; la forme exacte autorisée « 0.5 » est utilisée, sans changer les quantités ou le catalogue. Les deux rejeux sont identiques à l'octet près.

Aucun changement du moteur, aucun statut de causalité réelle. C7 doit spécifier les modèles nuls au regard de l'estimand causal ou observationnel ; C8 doit qualifier la résolution, le support, l'accès à l'intervention et les hypothèses structurelles. Une procédure universelle peut conserver cette prudence sans prétendre à une loi physique universelle.
