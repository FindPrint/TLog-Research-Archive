# S116-B — Quand la référence dimensionnelle devient-elle identifiable ?

**Résultat :** le seuil conditionnel de S115 s'écrit D_c=a(p+1). Il existe un diagnostic exact qui ne nécessite ni extrapolation à horizon infini ni apprentissage du seuil : comparer deux bandes dyadiques du moment de **retour local compensé par une mesure indépendante de λ**. Toutefois, le diagnostic perd son interprétation près du pas du réseau et sur support borné. Un système en dimension 4 peut alors sembler sous-marginal, marginal ou franchement divergent suivant la fenêtre, alors que le système ne change pas. Aucun test de domaine réel ne résulte de ce calcul.

## 1. Identité sur horizon fini

Modèle homogène continu : P_D(0,t)=C(D,a)(κt)^(-D/a)e^(-λt), λ>0, κ>0, 0<a≤2. La dimension spatiale D et l'exposant de transport a sont distincts. En normalisant les unités par t₀=1, p∈{0,1,2}, B=p+1−D/a, le moment réduit jusqu'à W est I(λ,W)=∫₁^W t^(B−1)e^(-λt)dt. Poser J(W)=∫₁^W t^(B−1)dt. Alors

- si B≠0, J(W)=(W^B−1)/B ; si B=0, J(W)=ln W ;
- e^(-λW)J(W)≤I(λ,W)≤e^(-λ)J(W).

Les bornes découlent immédiatement de 1≤t≤W et de l'intégrande positif. Pour tout W fini, I reste fini même au seuil B=0 et converge vers J lorsque λ diminue vers zéro. Une divergence n'est donc pas directement observable sur un enregistrement de longueur finie. Les 1 920 intégrales vérifiées (D=1…10, a=.5,1,1.5,2, p=0,1,2, W=2…4096 et λ=0,…,.1) concordent entre quadrature adaptative et quadrature Gauss-Legendre à 4,05×10⁻¹³ au plus sur le logarithme de l'intégrale. Les 480 cas où λW≤.1 (λ>0) restent à moins de 10 % de J.

## 2. Mesurer le côté du seuil sans moyenner les estimateurs

Définir M_p(T)=∫_T^(2T) t^p P_D(0,t) dt. Le rapport entre M_p(2T) et M_p(T) est sans dimension, donc comparable sans comparer les densités absolues entre D différents. La pente observée B_brut=ln(M_p(2T)/M_p(T))/ln2 vérifie

    B − 2 λT/ln2 ≤ B_brut ≤ B − λT/ln2.

Preuve : après t=Tv, le rapport des intégrales contient 2^B et la moyenne positive du facteur exp(−λTv) pour v∈[1,2]. Cette moyenne appartient à [exp(−2λT),exp(−λT)].

Si l'on connaît λ par une mesure indépendante, on définit M_p^c(T) en intégrant le retour multiplié par exp(λt). Alors

    ln[M_p^c(2T)/M_p^c(T)] / ln2 = B,
    D = a(p+1−B).

La dimension de référence n'est pas ajustée sur les données : B=0 correspond à D_c=a(p+1). Pour a=2, les trois moments ont les références 2, 4, 6 ; lorsque a=.5,1,1.5,2, le premier moment a les références 1,2,3,4. Deux changements de moment sur les mêmes observations ne constituent pas trois preuves indépendantes. Exactement, dans ce modèle B_(p+1)−B_p=1. Le triplet teste la cohérence d'un mécanisme, pas trois dimensions de systèmes distincts.

**Résultats :** 2 160 cellules contrôlées, correction exacte à 1,96×10⁻¹⁴ près. Sans correction :
- 282/2 160 signes sont modifiés ; 138 véritables B>0 deviennent négatifs.
- Tous les 144 cas B=0 deviennent négatifs.

### Intervalle d'applicabilité C8

Si |λ_cal−λ|≤δ, erreurs relatives indépendantes de chaque moment de bande ≤ε<1, l'erreur de pente est bornée par

    |B_mesuré−B| ≤ [2δT + ln((1+ε)/(1−ε))]/ln2.

Preuve : après correction par λ_cal, le même argument de moyenne pondérée encadre le facteur exp((λ_cal−λ)Tv) ; le rapport des deux mesures apporte un facteur de [ (1−ε)/(1+ε), (1+ε)/(1−ε)]. L'intervalle ne vaut que si le modèle et ces bornes sont justifiés **avant** mesure. En particulier, le poids exp(λt) peut amplifier des erreurs additives et le fond de mesure ; les erreurs relatives bornées ne sont pas garanties par les données instrumentales réelles. Inutile de déclarer la criticité quand l'intervalle recouvre zéro : statut indéterminé. Avec une incertitude déclarée de 10 % sur λ et 1 % ou 5 % sur chaque bande, les quatre erreurs relatives extrêmes (±δ, ±ε opposés entre bandes) sont évaluées par cellule :

| Contrôle | Résultat |
|---|---:|
| Intervalles testés |17 280|
| Valeur vraie couverte |17 280|
| Signe décidable |13 777|
| Abstentions |3 503|
| Faux signe décidé |0|

La borne est presque saturée (rapport erreur/budget 0,999958). Ce n'est pas une garantie de couverture statistique quelconque : aucun échantillon empirique ni bootstrap. Sans a connu, D/a seul identifiable : (D=2,a=1) et (D=4,a=2) ont exactement les mêmes pentes des trois moments normalisés dans 54 comparaisons. Les amplitudes absolues peuvent différer et ne constituent pas le diagnostic de ratio.

## 3. Support fini et ordre des limites

Sur le tore discret de L points et D axes, spectre séparable ω_j=[4sin²(πj/L)]^(a/2), κ=1, l'observation locale est q_L(t)^D, q_L=L⁻¹∑exp(−tω_j). Pour a=2 c'est le réseau de diffusion usuel ; pour a≠2 le test est celui d'un générateur fractionnaire **séparable**, non d'un modèle isotrope générique. La valeur ω₀=0 entraîne q_L(t)≥1/L. Avec γ=min_{j>0} ω_j, on a 1/L≤q_L(t)≤[1+(L−1)e^(−γt)]/L.

Le ratio dyadique du moment compensé ne peut plus être assimilé à 2^B. Par monotonicité du noyau et par sa borne,

    p+1 − D ln(1+(L−1)e^(−γT))/ln2 ≤ B_hat ≤ p+1.

Appliquer cette borne ne signifie pas que l'échelle soit résolue : à T suffisamment grand, B_hat tend vers p+1 pour **toutes** les dimensions. Une valeur non marginale apparaît même à D=D_c. Le plateau spatial et l'absence d'un point critique temporel sont distincts.

| T | cellules | écart à B ≤ .1 | écart à p+1 ≤ .1 | B<0 et pente >0 |
|---:|---:|---:|---:|---:|
|1|360|40|0|1|
|4|360|170|1|44|
|16|360|93|117|158|
|64|360|74|210|202|
|256|360|30|273|240|
|1 024|360|26|325|258|
|4 096|360|0|333|276|
|16 384|360|0|360|276|
|65 536|360|0|360|276|

Sur 3 240 cellules, 1 726 pentes sont >.1 alors que B<0 dans la théorie du support infini. À aucun moment on ne les assimile à une véritable divergence du système mesuré. À T=4, seulement 170/360 cellules satisfont la tolérance descriptive à l'exposant infini ; les fenêtres optimales dépendent de la dimension, du transport et du réseau déclaré.

**Témoin unique sans changement du système** : D=4,a=2,p=1,L=64 (donc B=0), mêmes données analytiques, fenêtres T successives :

|T|pente B_hat|
|---:|---:|
|1|−0,200572|
|4|−0,035194|
|16|−0,008280|
|64|+0,060366|
|256|+1,690679|
|1 024|+1,999955|

Le premier moment semble presque logarithmique dans les fenêtres intermédiaires, puis tend vers le régime de plateau spatial. Le seuil n'a pas bougé. Le même phénomène peut produire des orientations opposées selon les moments et les estimands : il faut garder les supports déclarés, le vecteur signé et les fenêtres, pas moyenner la dimension ou forcer 4.

Vérification : quadratures gaussiennes d'ordre 64 vs 128, erreur absolue maximale de pente 4,62×10⁻¹⁴. 27 cas comparés à une construction indépendante de matrice du générateur, suivie d'exponentielle matricielle et quadrature adaptative : écart maximal 2,57×10⁻¹³.

### Ordre des limites et coefficient de divergence (volet B2)

À support borné, q_L→L⁻¹. Lorsque λ→0 et L fixe, le moment infini non compensé J_L(λ)=∫₁∞t^p q_L(t)^D exp(−λt)dt possède toujours le terme dominant L⁻ᴰΓ(p+1) λ^(-(p+1)). Preuve quantitative : la borne spectrale donne après développement binomial

    A_lower = Γ(c,λ)/Γ(c)
    A_upper = Σ_{j=0}^D binom(D,j)(L−1)^j [λ/(λ+jγ)]^c Γ(c,λ+jγ)/Γ(c)
    A = λ^c L^D J_L(λ)/Γ(c), c=p+1.

Lorsque λ→0, le terme j=0 tend vers 1, tous les j>0 vers zéro à L fixe ; par encadrement A→1. À support infini, le comportement de S115 dépend de B : ces deux procédures asymptotiques ne sont pas uniformément interchangeables. En particulier pour B<0, l'intégrale tend vers une valeur finie à support infini, alors qu'elle diverge à chaque L fixé. Pour B=0, elle diverge logarithmiquement sur support infini mais en puissance à L fixé. Pour le réseau infini, le spectre se transforme en intégrale, dominée aux grands temps par le voisinage ω≈|ξ|^a, d'où le facteur t^(-D/a).

Le contrôle séparé B2 (protocole addendum gelé avant calcul) vérifie directement le rapport A par séparation analytique du plateau et integration numérique de la correction. Deux quadratures et une vérification adaptative donnent une erreur relative ≤4,98×10⁻¹⁴ ; reste de queue ≤5,51×10⁻²⁸.

|λ/γ|A à ±10 % de 1 (sur 108)|écart absolu médian à 1|
|---:|---:|---:|
|1|0|100,64|
|.01|57|0,07237|
|.0001|78|0,00019485|
|10⁻⁶|89|1,42×10⁻⁸|
|10⁻⁸|98|1,04×10⁻¹³|

Un extrême D=10, a=.5, p=0, L=256 reste loin de la limite même quand λ/γ=10⁻⁸ (A≈7,74×10⁹). Le plateau a coefficient L⁻ᴰ très petit ; la contribution de temps courts peut dominer jusqu'à des échelles au-delà de toute fenêtre accessible. C8 doit tenir compte non seulement du rapport au temps de mélange mais aussi de l'amplitude relative du plateau et du transitoire, ainsi que des limites de résolution. Aucune fenêtre commune ne garantit ici le régime asymptotique pour toutes les géométries.

## 4. Lien avec les huit classes

- C1 : confinement ou support fini (à distinguer d'une fuite physique) ; C2 : saturation et effets de pas/horizon.
- C3 : transition géométrique/estimand et dimension critique conditionnelle ; C4 : retour indépendant de λ, pas synonyme du D estimé.
- C5/C6 : les descripteurs dynamiques ne peuvent lever l'alias D/a ou attribuer un chaos au seul signe ; C7 : témoins et hypothèses nulles du noyau, support et transport ; C8 : incertitude sur λ, support, résolution, véritable rapport b et conditions de compensation.

La forme originale TLog(D,R,b)=(D−R)ln b est préservée. À R=a(p+1), elle est égale à −a B ln b dans le modèle, et non à la croissance absolue du moment. Une référence commune 4 ne résulte pas de l'identité. Rien n'autorise les 29 estimateurs descriptifs à être assimilés directement à la dimension analytique D. Le test primaire a 32 481 contrôles, le volet B2 1 620, deux rejeux identiques. Code et résultats sont publics (données exclusivement analytiques / synthétiques) ; ni verdict physique, ni modification du monolithe.

## Rejouer

```bash
python compute.py --output results_replay.json
python finite_lambda.py --output finite_lambda_replay.json
cmp results.json results_replay.json
cmp finite_lambda.json finite_lambda_replay.json
sha256sum -c SHA256SUMS
```

Versions utilisées : Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Les tableaux JSON contiennent les conditions et mesures de chaque cellule. Les preuves sont conditionnelles aux hypothèses mathématiques et à la précision de calcul, non à une cohorte réelle ou à un seuil choisi après lecture.
