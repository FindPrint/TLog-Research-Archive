# S115 — Ralentissement critique, retour spatial et dimension : pont conditionnel TLog

**Conclusion : un résultat mathématique exact, pas une loi physique universelle confirmée.** V3.5.0 reste gelée. Les 29 estimateurs sont conservés individuellement, ainsi que leurs familles et les huit classes. Aucun verdict automatique de régime.

## A/B — Deux sources expérimentales indépendantes

- [Levures, Dai et al.](A/README_S115_A.md) (Science, DOI 10.1126/science.1219805) : accès brut bloqué par authentification, cinq mesures quotidiennes par culture selon le protocole publié. Pas de concaténation de cultures, pas de score TLog.
- [Instabilité élastique, Gomez et al.](B/README_S115_B.md) (Nature Physics, DOI 10.1038/nphys3915) : 120 trajectoires, 25–85 points, aucune à cadence régulière. 40 couples positifs de la figure 4, validation descriptive par bande : MAE logarithmique 0,21379 (constante), 0,11953 (exposant −1/4), 0,11262 (exposant libre). La réduction de 44,1 % contre la constante n'est pas une validation de TLog. Le délai de basculement n'est pas le temps de retour à une perturbation indépendante. Les données sources ne sont pas redistribuées.
- [Retour spatial écologique](root/SOURCE_SPATIALE_FR.md) : qualification documentaire, données brutes non obtenues. Pas de scores.

## C — Retour temporel et spatial

Pour un modèle linéaire stable homogène, ∂tu = κΔu − λu avec κ,λ>0, le retour uniforme donne τ=1/λ et la récupération plane stationnaire ℓ=√(κ/λ). Donc ℓ²/τ=κ. Quadrupler τ double ℓ si κ est fixe, ne modifie pas ℓ si κ est divisée par quatre, et divise ℓ par deux si κ est divisée par seize. Cette relation ne distingue aucun D : prendre un ralentissement pour la preuve d'une dimension serait erroné. Sur un treillis, la relation exacte devient cosh(h/ℓ_h)=1+λh²/(2κ). 72 profils bornés confrontés à une résolution tridiagonale indépendante : erreur absolue maximale 4,18×10⁻¹⁴.

Pour le générateur fractionnaire −κ(−Δ)^{a/2}−λ, 0<a≤2, l'intégrale radiale de Fourier donne le retour local P_D(0,t)=C(D,a)(κt)^(−D/a) exp(−λt). En comparant deux temps t₂/t₁=b>1, les constantes et les unités s'éliminent :

    D = −a [ ln(P_D(t₂)/P_D(t₁)) + λ(t₂−t₁) ] / ln b.

À a et λ communs entre D et R :

    −a ln[(P_D(t₂)/P_D(t₁))/(P_R(t₂)/P_R(t₁))] = (D−R)ln b.

C'est exactement la structure de TLog pour n=b (rapport d'échelles, non nombre de lignes), mais **pour toute référence R**. Si λ diffère, le membre de gauche contient également a(λ_D−λ_R)(t₂−t₁). Si a est inconnu, seul D/a est identifiable. D=2,a=1 et D=4,a=2 présentent la même forme normalisée. Deux temps ne séparent pas λ et D sans mesure indépendante ; trois temps distincts le font mathématiquement sous ce modèle, mais avec une forte sensibilité au bruit lorsque b≈1.

2160 configurations continues : erreur maximale de l'identité de dimension 1,25×10⁻¹⁴, de l'identité TLog 1,43×10⁻¹⁴. Sur 1800 treillis périodiques finis, même avec λ exact, la médiane d'erreur relative de dimension atteint 30,3 % à t₁=.125, 4,18 % à t₁=4, 65,1 % à t₁=64 : effets du pas et de la saturation du support. Aucune adoption générale.

## C2 — Origine conditionnelle de 4

Le moment local p du retour, normalisé à t₀>0, est gouverné, à une constante près, par

    I_p(r)=∫₁∞ v^(p−D/a) exp(−rv) dv, r=λt₀.

En posant B=p+1−D/a, lorsque r→0⁺ : I~Γ(B)r^(−B) pour B>0, I~−ln(r)−γ pour B=0, et I→1/(−B) pour B<0. La dernière limite découle de la convergence dominée, les deux autres du changement y=rv et de l'intégrale exponentielle au seuil. D_c=a(p+1) : en diffusion ordinaire a=2, moments p=0,1,2 → références 2,4,6. Pour le premier moment, D=4 donne une croissance logarithmique alors que (D−4)ln b=0. Le choix de l'observable et du transport est essentiel. 840 cellules et 2400 contrôles ; quadrature relative maximale 7,11×10⁻¹⁵. Voir root/NOTE_MOMENT_CRITIQUE_FR.md.

## D — Les 29 estimateurs traversent les classes, mais ne sont pas D

540 requêtes, 111 batteries F3 uniques, 15660 sorties demandées (3219 uniques). Les courbes uniformes et planes possèdent des alias exacts entre dimensions; la lecture spatiale est déclarée dans le protocole, mais l'ordre moteur est non déclaré, pas un temps fictif. Exemple retour local, λ=.08, κ=.5, n=512 :

| Estimateur | D physique=2 | D=4 | D=8 |
|---|---:|---:|---:|
| Higuchi |1,3083|1,5129|1,7453|
| CorrelationD2 |.652108|.588832|.426973|
| InformationD1 |.445432|.344394|.248324|
| LevinaBickel |1,721879|2,755805|1,915717|

Les orientations opposées ne doivent pas être écrasées en moyenne. Les mesures ne partagent ni unités ni estimands. C1 : amplitude et étendue ; C4 : τ et ℓ indépendants dans le modèle ; C2/C3/C5/C6 : réponses descriptives différentes ; C7 : aliases exacts ; C8 : qualification de support. L'audit reproduit les 111 batteries à l'identique : parmi elles, 64 TwoNN et 1 LevinaBickel dépassent m=6 malgré une valeur disponible ; par exemple TwoNN 13,42295 pour D=2. Ne pas écrêter. C'est une alerte de compatibilité du modèle local, à distinguer de la disponibilité numérique. Une dimension physique ne peut être certifiée par cette valeur. Aucune preuve de cascade anticipatrice ni de supériorité des 29.

## Rejeu et statut

64 619 assertions du banc C, 3557 contrôles d'audit, 2400 contrôles des moments ; sorties exactes entre deux exécutions. Python, NumPy, SciPy et V3.5.0 SHA-256 8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be. Variables d'environnement TLOG_V350 : chemin vers le monolithe original. Les fichiers root/bridge.py, root/moment.py, root/audit.py reproduisent les synthèses et les détails synthétiques. Les scripts de qualification A/B documentent leurs entrées respectives. Les résultats analytiques et simulations sont distincts de la qualification expérimentale. Aucune source humaine ni donnée sous licence restrictive n'est jointe.

**Suite recommandée :** chercher une expérience où la réponse temporelle, le transport et la géométrie sont mesurés indépendamment ; calibrer chaque ancre selon ses propres conditions et échelles, vérifier le conflit de support TwoNN/LevinaBickel en C8 séparément. La théorie originale et sa référence 4 restent intactes et falsifiables.
