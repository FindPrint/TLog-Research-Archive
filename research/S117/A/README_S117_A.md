# S117-A — Inférence inverse : distinguer l'ensemble compatible, les questions et l'acquisition

**Conclusion scientifique :** le Monte-Carlo inverse uniforme est une approximation utile pour explorer les hypothèses, mais ni son absence de résultat ni un singleton empirique ne certifient l'identifiabilité. Le diagnostic exact doit être conditionnel au catalogue, au modèle d'observation et aux bornes de mesure. Les questions sur les mécanismes, la dimension ou le transport ont des réponses différentes sur les mêmes données. Une acquisition supplémentaire ciblée peut lever une ambiguïté, mais peut également induire une fausse certitude si sa calibration est erronée.

Toutes les observations et tous les systèmes de ce volet sont synthétiques. Aucun verdict physique, domaine spécifique ou modification de la théorie/du monolithe n'est produit.

## 1. Contrat mathématique fini

Pour un état θ=(M,L,A,D,α,λ,κ,c,d), le catalogue cartésien fixé contient 11 520 possibilités. M : mono-exponentielle ou mélange de deux relaxations ; L : support infini ou réseau périodique fini ; A : acquisition locale ou uniformisée ; D : dimension 1–10 ; α : transport fractionnaire .5–2 ; λ,κ : taux de retour et transport ; c,d : dérive instrumentale commune et différentielle. Les deux capteurs lisent le même retour, avec gains temporels e^(c(t−1)) et e^((c+d)(t−1)). ADOPTER UNE ACQUISITION UNIFORME EST UNE CHOSE DIFFÉRENTE DE DÉMONTRER UN CONFINEMENT.

Pour le continu local simple, la lecture logarithmique primaire (la constante physique se simplifie) est

    y(t) = −(D/α) ln(t) − (λ−c)(t−1).

Le rapport temporel ne sépare donc ni D/α, ni λ−c. Au réseau périodique local, remplacer la décroissance géométrique continue par D ln(q_L(t)/q_L(1)), avec q_L(t)=L⁻¹Σ_j exp(−κt ω_j), ω_j=(4 sin²(πj/L))^(α/2). C'est le générateur séparable déclaré, non la forme isotrope fractionnaire générale. À l'acquisition uniforme, le facteur géométrique disparaît : ni D ni L ne deviennent identifiables par davantage d'échantillons de cette même observation.

Pour des observations vectorielles o_j avec écart absolu garanti ε_j, l'ensemble exact est

    S(o) = {θ∈Catalogue : |f_j(θ)−o_j|≤ε_j pour chaque j observé}.

À chaque question Q appartient la projection Q(S), pas une dimension moyenne ni un verdict global. Un singleton Q(S) répond conditionnellement à la question Q. Une projection à plusieurs possibilités impose maintien des hypothèses : une valeur absente est exclue seulement dans le modèle et les bornes déclarés. S vide indique incompatibilité avec le **catalogue**, non échec de la nature. En pratique, les limites sont aussi calculables par sous-ensemble puis projection ; un sur-ensemble certifié peut permettre une réponse conservatrice, pas un sous-échantillonnage non exhaustif.

**Propriété démontrable.** Si θ_vrai appartient au catalogue et toutes les bornes sont valides, il appartient à S(o). Donc aucune projection singleton ne peut être fausse dans ce contrat. L'intersection par étages est commutative ; de nouvelles observations qualifiées rétrécissent S ou le vident si le contrat n'est pas applicable. L'ordre micro, méso, macro ne devrait pas changer le résultat, sauf modification des supports/observations réellement mesurés.

## 2. Réserve à trois niveaux et 15 questions

320 mondes indépendants en simulation : 144 catalogue, 128 hors grille (4 écarts distincts ×32) et 48 avec biais primaire caché. Hypothèses, graines, seuils et acquisitions gelés avant résultats. Aucun réajustement sur la réserve. Fenêtres disjointes micro t=1.25–2, méso t=4–16, macro t=32–64, chacune sur les deux canaux avec bruit borné ±.03 en log-ratio. Les modes d'acquisition calculés n'introduisent pas de vraie chronologie spatiale. Les niveaux sont aussi cumulés par intersection.

Nombre de réponses singleton sur les mêmes 144 mondes en catalogue :

| Niveau |Mécanisme|Support|Acquisition|D|α|λ|κ|Orientation D−4|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Micro |70|32|137|44|44|82|40|57|
| Méso |144|65|144|63|63|118|49|66|
| Macro |140|70|144|61|60|116|47|65|
| Micro+méso |144|66|144|64|64|119|49|66|
| Trois niveaux |144|73|144|64|64|119|49|66|

Les 144 mécanismes sont départagés dans ce catalogue restreint, mais D ne l'est que 64 fois. Toutes les décisions conditionnelles sont cohérentes avec les vérités connues (aucune exclusion vraie, cinq niveaux). Le passage du micro au méso apporte des informations distinctes ; le macro améliore surtout le support. Même après les trois niveaux, l'ensemble moyen contient 145,99 hypothèses et les orientations D−2, D−4, D−6 ne sont décidées que dans 68, 66, 66 mondes. Les orientations conditionnelles de S115–S116 D−α(p+1) avec p=0,1,2 sont chacune résolues 73/144 ; elles ne sont pas des preuves universelles. Les questions ne sont pas synonymes.

Deux alias exacts ont été construits :
- continu local : (D=2,α=1,λ=.02,κ=.5,c=0) vs (D=4,α=2,λ=.08,κ=2,c=.06), d=.03. Même D/α et même λ−c : 16 log-ratios identiques à 8,89×10⁻¹⁶ près (écart flottant). Sept questions différentes, notamment D, λ et le signe autour de 4.
- acquisition uniforme : (D=1,α=.5,L=infini,λ=.02,c=0) vs (D=10,α=2,L=64,λ=.08,c=.06), mêmes taux effectifs. Aucun nombre de fenêtres identiques ne distingue le support et D. On ne peut donc pas résoudre empiriquement une ambiguïté exacte par le seul volume de données.

## 3. Ce que le Monte-Carlo inverse uniforme rate

Les tirages de B=64,256,1024 candidats sont sans remise, 12 répétitions par monde, emboîtés au sein de chaque tirage, mêmes candidats pour toutes les fenêtres. Ils explorent exactement le même catalogue. Ils ne représentent ni un échantillonnage postérieur informé ni l'ensemble de toutes les techniques Monte-Carlo. Les résultats sont mesurés ici sur les 144 mondes nominaux, 1 728 réplications à chaque B, trois niveaux ensemble.

|B|MC vide malgré S exact non vide|Véritable état absent du MC|Fausse certitude D (singleton MC, ambiguïté exacte)|D singleton faux|Signe D−4 singleton faux|
|---:|---:|---:|---:|---:|---:|
|64|1 064|1 717|285|248|230|
|256|840|1 687|32|25|47|
|1 024|719|1 562|43|29|12|

Les chiffres de fausse certitude ne sont pas monotones parce que les ensembles vides se transforment d'abord en singletons puis en ensembles plus riches : moins de refus ne garantit donc pas moins de fausses décisions. À B=256, les 840 ensembles faussement vides sont cohérents avec le total attendu 841,73 sous tirage uniforme. Augmenter le nombre de tirages n'abolit pas les alias exacts ; au contraire il peut exposer des hypothèses incompatibles avec l'unicité revendiquée.

Si K états rares représentent une hypothèse dans N, la probabilité de ne jamais la voir après B tirages sans remise est

    P_miss = C(N−K,B)/C(N,B) = Π_{i=0}^{B−1}(1−K/(N−i)).

Pour une hypothèse unique sur 11 520, B=256 la manque avec probabilité **97,7778 %** ; même B=1024 la manque à 91,1111 %. Pour K=16, B=256 : 69,7814 %. Contrôle par 10 000 tirages hypergéométriques indépendants pour chacun des 15 couples (K,B), toutes les différences absolues <.025. Ce sont les probabilités exactes de ce dessin uniforme, pas des probabilités physiques ni de culpabilité causale. Un échantillonnage informé peut améliorer l'efficacité, mais n'apporte pas à lui seul une garantie d'exhaustivité.

## 4. Une acquisition complémentaire ciblée par question

À partir de S obtenu micro+méso, les 11 sondes indépendantes simulées ont chacune un coût nominal de 1. Parmi elles : mesure propre de λ, de κ, de D par géométrie, de α, de c et d par étalonnage, du support/protocole, de la réaction et deux sondes Fourier. Ces mesures sont **indépendantes dans le modèle simulé**, mais cela ne certifie ni leur disponibilité, ni leur coût identique, ni leur indépendance dans une expérience. 
Pour Q et une sonde f, choisir le plus petit maximum possible de |Q(S∩S_f(o))| sur les mesures compatibles. Le maximum se calcule en triant les prédictions f(θ) puis en balayant une fenêtre de longueur 2ε. Chaque label est compté une fois, pas les états majoritaires. Aucun résultat réservé ne guide le choix.

Comparaison à coût unitaire, réponse singleton correcte :

| Question | Exact minimax | Toujours λ | Planificateur MC-256, évaluation par S exact |
|---|---:|---:|---:|
| D |144/144|64/144|65/144|
| α |144/144|64/144|41/144|
| Orientation D−4 |144/144|66/144|64/144|
| Mécanisme |144/144|144/144|74/144|
| Acquisition |144/144|144/144|74/144|

Le planificateur MC ne peut pas sélectionner de sonde dans 70/144 mondes parce que sa sous-population compatible est vide ; les autres acquisitions sont ensuite évaluées par **le vrai ensemble exact**, non par MC. Mécanisme et acquisition sont déjà séparés avant coût additionnel, une mesure supplémentaire pour ces seules questions n'est pas nécessaire en pratique. Pour D et α, une mesure directe qualifiée (±.35 pour les entiers D, ±.06 pour le catalogue α) suffit aussi mathématiquement à éliminer les autres valeurs : la procédure adaptative n'a donc démontré **aucune supériorité face à une mesure directe disponible** et aucune économie réelle. Son intérêt est de choisir parmi des sondes lorsque certaines sont coûteuses, absentes ou peu discriminantes, et de distinguer les objectifs. Dans le cas D, la sonde géométrique est choisie 71/144 fois, tandis que dans le cas α, deux fréquences Fourier sont choisies 81/144 fois (le reste par λ, κ, support). Le second critère départage toutes égalités par réduction maximale de l'ensemble complet. Aucun label postérieur n'est consulté pour décider le choix.

## 5. Hors catalogue et biais inconnus

Aux trois niveaux cumulés, le modèle rejette 32/32 λ hors grille .05, 16/32 α hors grille 1.25, 31/32 supports L=32 (LOCAL), 32/32 mélanges TRIPLE et 48/48 biais différentiels cachés. Mais accepter ne signifie pas correspondre à la vérité : 16 états α hors grille subsistent ; une réalisation L=32 produit exactement **un support singleton L=64**, parmi deux candidats compatibles. D=4 est correctement proposé dans ce même témoin, ce qui montre que la dimension et le support ne se certifient pas mutuellement. Aucune catégorie de hors catalogue n'est forcée à entrer.

### Addendum A2 : la fausse certitude malgré deux capteurs

48 nouvelles configurations synthétiques disjointes, contrat addendum gelé avant calcul. Mono-exponentielles UNIFORM, véritable λ=.32 ; ajouter sur les **deux capteurs** une dérive commune cachée +.24(t−1). La lecture observée vérifie exactement −.32(t−1)+.24(t−1)=−.08(t−1), mêmes observations que λ=.08 sans dérive. Le modèle du réseau peut être exact et pourtant le contrat instrumental faux. Contre-exemple complémentaire : raisonner sur D après une mesure géométrique mal calibrée, décalée d'une unité, non réalisable dans la borne nominale ±.35.

| Test construit | Résultat |
|---|---:|
| Vérité retenue avec lecture nominale |48/48|
| Ensemble non vide avec dérive commune cachée|48/48|
| Mauvais λ singleton avec dérive commune cachée|48/48|
| Vrai λ extérieur, mesure indépendante => ensemble vide|48/48|
| D singleton correct avec géométrie propre|48/48|
| D singleton faux avec géométrie biaisée +1|48/48|
| Seconde géométrie indépendante propre => ensemble vide|48/48|

L'alias commun est exact à 3,56×10⁻¹⁵ près. Ces témoins adversariaux ne mesurent pas un taux d'erreur réel. Ils prouvent qu'un singleton de modèle exact sous contrat faux peut donner confiance erronée, même sans bruit aléatoire substantiel. Il faut privilégier **C8 qualification de l'observation et C7 témoins indépendants**, non un seuil universel ou une probabilité inventée. La redondance de capteurs partageant le même biais n'est pas la complémentarité.

## 6. Reproductibilité, liens théorie et verdict

3909 assertions banc primaire et 144 addendum. Un audit indépendant reconstruit le catalogue par survie normalisée directe, spectre cosinus et inégalités d'intervalle distinctes, compare les cardinalités et décisions sur les 320 mondes : 2130 contrôles exacts, 24 contrôles MC ciblés, 158 contrôles du choix de mesure ; 1584 évaluations indépendantes de fenêtres par brute force. Résultats et addendum rejoués à l'octet près. Aucune des 29 mesures historiques n'est remplacée ici : elles pourront alimenter S seulement après avoir vérifié leurs estimands et des bornes métrologiques justifiées individuellement. La procédure doit conserver les 15 questions distinctes des huit classes physiques candidates, leurs réponses et les témoins.

C1 support/confinement ; C2 observation et saturation ; C3 D et référence conditionnelle ; C4 λ indépendant ; C5 évaluation de structure et alternatives, C6 dynamiques sans assimilation automatique au chaos ; C7 catalogue alternatif, réfutation et contrôles ; C8 acquisition, précision, biais, résolution et possibilité de mesure. Les ambiguïtés exactes sont identifiables en tant qu'ambiguïtés et ne doivent pas être écrasées entre classes. C'est un contrat inverse mathématique universel dans sa syntaxe de qualification, non une loi physique universelle. TLog et référence 4 restent intactes.

Reproduction :

```bash
python inverse.py --output replay.json
cmp results.json replay.json
python hidden_bias.py --output hidden_bias_replay.json
cmp hidden_bias.json hidden_bias_replay.json
python audit.py
sha256sum -c SHA256SUMS
```

Versions utilisées Python 3.12.16, NumPy 2.3.5. Scripts, JSON agrégés, témoins synthétiques et journaux ne contiennent aucune donnée personnelle ni source tierce. Ni calibration forcée de D, ni résultat réel.
