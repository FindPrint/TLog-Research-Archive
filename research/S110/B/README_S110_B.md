# S110-B — Qualification exacte de la référence, sans la choisir

**Contrat numérique optionnel de C8, issu de S109-D.** Aucune modification des 29 estimateurs, aucun nouveau détecteur, aucune calibration sur la cible, aucune sélection automatique de 4 ou d'une autre référence. Ce code ne mesure pas physiquement une acquisition, une dimension ou son incertitude : il évalue des déclarations explicites.

## 1. Identifiabilité algébrique

Pour `T_R=(D-R) l`, où `l=ln(b/b0)`, si le modèle déclaré est exactement l'addition linéaire non contrainte `a*T_R+c*l` et si le coefficient de `l` est libre, alors pour tout R' :

```
a*T_R+c*l = a*T_Rprime+(c+a*(Rprime-R))*l.
```

Toutes références réelles conduisent à des familles de prédictions identiques par reparamétrisation. À `l` fixé identiquement pour toutes les lignes, un intercept libre `k` donne aussi `a*T_R+k = a*T_Rprime+(k+a*(Rprime-R)*l)`. Une régularisation qui n'est pas invariante sous cette transformation, une pénalité ou une contrainte additionnelle peut rompre l'équivalence des problèmes d'ajustement ; cela n'identifie pas forcément une référence physique. Le sélecteur de structure est une **déclaration** du modèle admissible exact, pas un test qui examine un modèle arbitraire. Pour tout modèle non décrit, l'identification est non établie.

## 2. Qualifier l'étalon extérieur

Les bornes déclarées exactes D∈[d_lo,d_hi], R∈[r_lo,r_hi] donnent, sur leur produit cartésien, l'ensemble possible de D−R : [d_lo−r_hi,d_hi−r_lo]. Le signe est garanti *conditionnellement* aux bornes honnêtes, uniquement quand l'intervalle est entièrement d'un signe strict, ou exactement {0}. Les intervalles touchant ou traversant zéro restent indéterminés. Les orientations `l>0`, `l<0`, `l=0` sont rendues séparément. Aucune échelle physique ni observation future n'est inférée.

Le code compare aussi D à 2,3,4,5,6 pris comme hypothèses fixes, que l'étalon existe ou non. Un intervalle d'étalon compatible avec un seul nombre entier de la liste ne signifie pas une identification de la référence continue, et aucun candidat entier compatible n'interdit pas un étalon non entier. Par exemple R=17/4 peut être déclaré sans qu'un entier ne soit compatible. La valeur historique 4 reste intacte.

## 3. Schéma et sémantique

Fonction pure à intégrer : `_h8_c8_reference(request, *, cutoff)`.

```json
{
  "schema":"tlog-h8-reference-identifiability-v1",
  "model_structure":"free_log_scale_coefficient",
  "model_provenance":"modèle symbolique déclaré",
  "dimension":{
    "kind":"dimension", "estimand":"géométrie déclarée",
    "unit":"dimensionless", "provenance":"canal A étalonné",
    "bound_status":"declared_external_bound",
    "lower":"3.8", "upper":"4.2", "available_at_exclusive":96
  },
  "anchor":{
    "kind":"dimension", "estimand":"géométrie déclarée",
    "unit":"dimensionless", "provenance":"canal B indépendant",
    "bound_status":"declared_external_bound",
    "lower":"4.8", "upper":"5.2", "available_at_exclusive":96,
    "independence_declared":true
  }
}
```

- Les quatre valeurs autorisées de `model_structure` sont `free_log_scale_coefficient` (modèle additif précédent sans contrainte ni pénalité de pente), `fixed_scale_free_intercept` (échelle constante pour toutes les lignes et intercept non contraint), `fixed_log_scale_coefficient` et `unspecified`. Les deux dernières n'établissent pas l'identifiabilité. Ne pas utiliser les deux premières si une contrainte externe rend leurs hypothèses inapplicables.
- `dimension` et `anchor` sont optionnels, mais une comparaison étalonnée requiert les deux, deux bornes, le même estimand et le même type, l'unité littérale `dimensionless`. Les bornes de type `dimension` doivent être non négatives ; `log_scale_exponent` accepte des pentes signées. Le code ne transforme ni une entropie brute, ni une statistique dans une unité différente, ni un estimateur hétérogène en dimension.
- Les bornes exactes sont des entiers JSON (limite 1024 bits) ou chaînes ASCII décimales/fractionnelles sans espace, sans exposant scientifique (limite 256 caractères). Exemples `4`, `"3.8"`, `"19/5"`, `"0.0001"`. Les floats JSON et Python sont refusés pour éviter toute ambiguïté de représentation. Les résultats sont des chaînes rationnelles exactes en représentation canonique et peuvent être réutilisés comme valeurs d'annotation.
- `bound_status:"not_established"` doit omettre les deux bornes et interdit le certificat. Une déclaration indépendante est requise booléenne pour l'étalon, et les provenances doivent être textuellement distinctes. Elles peuvent mentir ou ne démontrer aucune indépendance réelle ; d'où les champs `independence_verified:false`, `bounds_verified:false` et `model_structure_verified:false`.
- Chaque paquet doit fournir `available_at_exclusive` positif, entier. Si l'un des paquets est déclaré disponible après `cutoff`, aucun contenu des paquets n'est interprété ou rendu et le statut est refusé. La disponibilité déclarée n'est pas une preuve physique. En cas de format invalide, l'API rejette explicitement par ValueError.
- Sortie : `alias.status:REFERENCE_NON_IDENTIFIABLE` si la structure indiquée permet l'identité mathématique, indépendamment du statut de l'étalon. Le tableau `fixed_reference_comparisons` préserve les cinq références. `independent_calibration` donne l'intervalle et les signes conditionnels, ou les raisons du refus. Les valeurs `physical_qualification:NOT_ESTABLISHED`, `prediction_validated:false`, `reference_4_unchanged:true`, `automatic_substitution_of_4:false` sont invariantes.

Le témoin JSON ci-dessus donne l'intervalle D−R exact [−7/5,−3/5], signe négatif pour une échelle croissante et candidat entier compatible 5 ; pourtant, `anchor_selected:null` et 4 historique intact. L'alias du modèle libre reste vrai, même si un étalon extérieur apporte des contraintes qui n'appartiennent pas au modèle d'ajustement libre.

## 4. Audit autonome et intégration

Le protocole a été gelé avant exécution. Le code est scellé dans GEL.sha256. L'oracle des tests utilise une reconstruction indépendante des coins des intervalles, sans importer les fonctions internes de calcul. Deux exécutions de l'audit ont produit des JSON strictement identiques à l'octet près.

| Contrôle | Résultat |
|---|---:|
| Assertions totales | 287 306 |
| Mondes d'intervalles (dimension/exposant signé) | 8 849 |
| Signes positifs / négatifs | 3 882 / 3 882 |
| Zéros exacts / indéterminés | 34 / 1 051 |
| Affectations rationnelles d'alias | 10 800, chacune pour deux identités |
| Erreurs de signe sous les bornes valides dans la grille | 0 |

L'audit vérifie aussi les nombres au-delà de 2^53, de très grands entiers, de très petits décimaux, les formats refusés, les unités, l'estimand, les statuts C7/C8, l'étalon manquant, la provenance, la borne non qualifiée, l'indépendance et les déclinaisons d'orientation. Il ne mesure aucune fréquence physique.

Le témoin de biais caché est volontairement contradictoire : D=3, étalon déclaré R=2 mais étalon latent R=4. Le code donne un signe positif conditionnel alors que le vrai signe serait négatif. Cela illustre exactement pourquoi une preuve de qualité d'étalon ne doit **jamais** être inventée.

Reproduction autonome (Python standard library ; aucun import d'estimateur) :

```sh
sha256sum -c GEL.sha256
python audit_reference.py --output audit.json
python audit_reference.py --output audit_replay.json
cmp audit.json audit_replay.json
sha256sum -c SHA256SUMS.txt
```

Le même script accepte `--candidate /chemin/TLog_V3_5_0_Universel_Candidate.py` pour appeler directement la définition intégrée dans le monolithe. Le fichier de fonction est un fragment de construction uniquement et le module autonome final est livré par S110-D ; il ne doit pas être installé séparément. Les tests du CLI et du scellement global relèvent de l'intégration D et de l'audit indépendant.

**Limitations.** Aucun échantillon réel, calibration empirique ou modèle prédictif n'est exécuté. Les contraintes sont des intervalles déclaratifs et non des IC à 95 %. Les deux mesures peuvent partager un biais caché. Le test de référence n'ajoute pas d'information conditionnelle aux entrées mêmes dont il dérive et n'est pas une preuve de causalité, de régime ou de référence critique universelle.
