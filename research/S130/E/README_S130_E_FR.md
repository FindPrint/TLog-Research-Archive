# S130-E — TLog V3.6.5 candidate : réponse et fluctuations indépendantes

**Candidat logiciel**, pas une validation physique supplémentaire. Le monolithe autonome conserve les 29 champs historiques, C1–C8, les nuls C7, le catalogue inverse, MC, le référentiel et les textes théoriques. C9/C10 restent des rôles candidats. La nouvelle option est une seule composante de l'observabilité H8 (section 03A), sans nouvelle route, sans apprentissage, sans chaîne de calcul supplémentaire ni remplacement de C4. Elle ne construit pas automatiquement D, ne sélectionne pas R=4, ne suppose pas de régime, et ne transforme aucune ancre en couplage.

## Identité exacte et portée

Pour un système linéaire stable fini déclaré, dx = −Ax dt + B dW, A = K + λI, K symétrique semi-définie positive, λ>0, p(t)=tr(exp(−At))/N, les moments de retour sur tout le temps sont R0=tr(A⁻¹)/N et R1=tr(A⁻²)/N. Si le bruit blanc isotrope a une covariance 2qI, q>0, fixe avec K sur les trois contrôles, la covariance stationnaire est C=qA⁻¹ et V=tr(C)/N=qR0. On a R1=−∂λ(V/q). Ces identités proviennent de S129-E ; elles n'établissent rien sur une dimension fractale ou une référence universelle.

L'option ne calcule **pas** la réponse à partir de la variance : elle compare deux acquisitions déclarées distinctes. R0/R1 sont des intervalles externes, mesurés ou bornés indépendamment, sur le même support d'état complet et les mêmes unités, incluant les queues temporelles (pas de troncature implicite).

Sur un contrôle positif λ−h, λ, λ+h (0<h<λ), la fonction V/q est décroissante convexe. Les deux sécantes donnent exactement une borne extérieure :
 
    [V(λ)−V(λ+h)] / (qh) ≤ R1 ≤ [V(λ−h)−V(λ)] / (qh).

Ce n'est pas une égalité de différence finie ni un estimateur ponctuel de dérivée. Les calculs utilisent des rationnels exacts (entiers JSON ou chaînes rationnelles/décimales ; pas de flottant JSON dans les nombres du contrat). Si q ou les variances ont des bornes, on propage l'incertitude par arithmétique d'intervalles extérieure. Les bornes négatives de la sécante brute sont préservées ; une seconde borne R1 exploite seulement 0≤R1≤1/λ² pour la comparaison. Les inégalités R1≥R0² et R1≤R0/λ sont nécessaires, non suffisantes. On vérifie des tests d'incompatibilité de ces bornes, mais on ne résout pas la faisabilité de covariance jointe. Il ne s'agit pas d'un intervalle de confiance bootstrap, d'une probabilité, d'un test de nul ou d'une calibration instrumentale.

La sortie `DISJOINT_CONDITIONAL` signale une disjonction sous hypothèses et intervalles déclarés ; `NOT_EXCLUDED_BY_OUTER_BOUNDS` signifie qu'aucune contradiction n'a été détectée. **Le recouvrement n'est ni une preuve de concordance physique ni une certification d'identifiabilité.** Aucun verdict de régime n'en découle.

## Interface et conditions

Dans une requête H8 ordinaire ou multiflux, fournir un cutoff exclusif explicite, puis `observability.response_fluctuation` avec schéma `tlog-h8-response-fluctuation-v1`. Voir `example_request.json` (entièrement synthétique). Chaque paquet model/response/fluctuations/noise contient les champs communs suivants :

- `available_at_exclusive` : disponibilité entière sur l'horloge déclarée, avant ou au cutoff. La disponibilité de l'assemblage doit être au moins celle de tous ses paquets.
- `support`, `clock` : identifiants littéraux de support complet et horloge commune. Aucun remappage ou alignement effectué.
- `acquisition_id`, `provenance` : texte non vide. Réponse, fluctuations et calibration bruit doivent avoir des identifiants distincts. Ils sont des déclarations, pas une vérification de l'indépendance des sources.

| Paquet | Déclaration stricte |
| --- | --- |
| model | law=finite_linear_symmetric_psd_plus_positive_control ; lambda et h exacts, même unité inverse temps ; state_dimension entier positif, normalized_full_state_trace_declared=true, k_fixed_declared=true ; time_unit, state_unit déclarés |
| response | basis=independent_external_response_bounds ; r0, r1 intervalles non négatifs de deux bornes ; lambda identique ; r0_unit = time_unit ; r1_unit = (time_unit)^2 ; full_time_integral_declared=true (borne sur la queue comprise) |
| fluctuations | basis=independent_external_variance_bounds ; minus, center, plus intervalles ; lambda_minus/center/plus exacts ; variance_unit=(state_unit)^2 ; stationary_declared=true, independent_from_response_declared=true |
| noise | basis=independent_external_noise_bounds ; law=white_isotropic_covariance_2qI ; q intervalle à borne inférieure strictement positive ; q_unit=(state_unit)^2/(time_unit) ; fixed_across_controls_declared=true, independently_calibrated_declared=true |

Les identifiants sont explicites, mais ne prouvent pas de fait externe. Les paquets du futur sont refusés avant décodage des valeurs ; les conflits de clock/support, réutilisation de source, unités ou grille sont des refus nommés. Les champs malformés renvoient une erreur CLI sans JSON partiel. En cas de bruit inconnu, anisotrope, variant au contrôle ou non indépendamment calibré, le pont est refusé, et la réponse directe qualifiée peut rester disponible sans comparaison. La sortie distingue `C10_candidate.qualification=INDEPENDENT_RESPONSE_ACQUISITION_DECLARED_ONLY` et `independence_verified=false`. La disponibilité d'une horloge commune est déclarée, non vérifiée ; `external_support_link_to_h8_verified=false`, `bounds_verified=false`. La qualité des bornes et l'indépendance expérimentale ne peuvent pas être déduites des identifiants.

### Contre-exemples

Deux systèmes scalaires A=2 et A'=4 avec Q=2A et Q'=2A' ont la même covariance stationnaire C=1, mais R0 vaut respectivement 1/2 et 1/4, R1 1/4 et 1/16. Une photographie de fluctuation ne permet donc pas de remplacer une réponse indépendante. De même, des taux 3,4,5 avec un bruit caché q=(9,6,5) produisent exactement V=(3,3/2,1), les mêmes fluctuations qu'un système A=(1,2,3) avec q=3. Une déclaration fausse du bruit peut conduire à un recouvrement apparent : la procédure ne la vérifie pas. Des déclarations trompeuses de clocks, de support, de trace ou de provenance ont la même limite de principe. Le contrat conserve cette distinction : il ne déduit pas un mécanisme causal du recouvrement.

## Utilisation

```sh
python TLog_V3_6_5_Universel_Candidate.py --verify
python TLog_V3_6_5_Universel_Candidate.py --selftest-all
python TLog_V3_6_5_Universel_Candidate.py --h8 --input example_request.json
python audit.py --parent /chemin/TLog_V3_6_4_Universel_Candidate.py --output audit_replay.json
```

Le résultat H8 est inchangé lorsqu'on n'active pas ce contrat, hors étiquette de version. Avec l'option, le rapport historique est également inchangé, hors ajout observability. Le JSON reste la sortie de référence ; les vues existantes sont conservées, aucun nouveau graphique et aucun recalcul n'est introduit.

L'exemple utilise A=2, h=1, q=3. R0=1/2 et R1=1/4. La borne brute R1 est [1/6,1/2] et le modèle A≥λI la resserre à [1/6,1/4]. C'est une vérification synthétique, pas une mesure physique nouvelle.

### Contrôles

- Parent V3.6.4 : d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d.
- Candidat : a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4.
- 25 sections scellées, 20 inchangées. 29 noms/classes et textes théoriques exacts.
- Audit indépendant du composant : 360 configurations spectrales rationnelles, 3 679 assertions ; bornes larges, petites distances jusqu'à h=10⁻¹⁰⁰, refus/alias/CLI. Aucune donnée réelle ou individuelle.
- 382/382 autotests complets, 333/333 unifiés via le runner de checkout local. Les 333 résultats communs des deux sorties sont exactement identiques ; les 49 natifs supplémentaires ont réussi.
- Audit de régression S127 inchangé : 1 910/1 910 assertions ; la commande historique est rejouée en fournissant la nouvelle candidate et le parent V3.6.3 (script et fixture S127 inchangés).
- Le contrôle CLI H8 simple et multiflux garantit la parité historique hors étiquette de version, et l'ajout du composant sans altération du rapport préexistant. Trois requêtes CLI invalides sont refusées sans sortie JSON partielle.
- CI locale : fichier exact validé dans un répertoire isolé, même verrou de dépendances que S127 ; le treizième job est préparé sans modifier les douze précédents. La réussite distante reste à vérifier séparément.
