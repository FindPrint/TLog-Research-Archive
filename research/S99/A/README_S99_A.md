# S99-A — Ising périodique 2D–5D : mesure indépendante du couplage quartique en échelle
**Campagne physique simulée, non expérimentale réelle.** Modèle ferromagnétique homogène standard, D topologique connu indépendamment de l'estimation, couplage phénoménologique mesuré avec les moments du magnétisme et la structure spatiale. V3.4.2 et la théorie originale intactes. Le protocole, la source du simulateur et le plan sont vérifiables dans `PRE_EXECUTION.sha256`, avant toute chaîne DEV/CAL/HELD. Le témoin D=2 L=4 seed 123 préliminaire est archivé hors campagne ; aucune sélection des tailles, températures ni seuils sur résultats. Les comparaisons fonctionnelles de modèles seront en B ; les lectures du registre des estimateurs sont en C, sans transformer les trajectoires Wolff en chrono physique.

## Résultat principal
192 chaînes, 196 608 observations brutes (**synthétiques**, jamais données privées), 4 chaînes indépendantes par cellule (48 cellules). 1500 pas d'échauffement puis une observation par 4 flips de cluster Wolff fixes ; 1024 mesures par chaîne. À champ nul, M total, énergie H et amplitude Fourier au plus petit vecteur d'onde mesurés à chaque observation. Les dimensions et longueurs sont déclarées indépendamment ; le couplage n'est pas créé à partir de TLog. Les observables :
- χ₀=N⟨m²⟩, χ=βχ₀, χ_abs=βN(⟨m²⟩−⟨|m|⟩²).
- U=1−⟨m⁴⟩/(3⟨m²⟩²).
- ξ_L=√(χ₀/⟨S_kmin⟩−1)/(2 sin(π/L)), avec S_kmin moyenne axiale des amplitudes Fourier quadratiques normalisées par N.
- u=g₄=3U(L/ξ_L)^D, mesure quartique à moment nul, ratio sans unité. Le schéma de couplage dépend de la définition de ξ_L et des conditions aux bords ; ce n'est pas directement un couplage nu.
- TLog initial avec référence 4 = (D−4)ln(b), b=L/L0, est un objet distinct. À D=4, ce terme est identiquement nul malgré la variation de u.

### Au point critique thermodynamique déclaré par littérature
Les βc (D=2 exact ; D=3–5 estimations) sont gelés, pas ajustés sur les données. Le point critique thermodynamique n'est pas une singularité de taille finie. Les IC95 sont des quantiles exploratoires de 256 rééchantillonnages de **quatre chaînes complètes**, et non de 4096 lignes supposées indépendantes ; leur couverture réelle n'est pas établie. DEV = deux premières tailles, CAL=troisième, HELD=quatrième.

|D|L (split)|g₄ [IC95]|ξ/L|U|χ₀|
|---:|---|---:|---:|---:|---:|
|2|8 (DEV)|2.1768 [2.1161 ; 2.2380]|0.9193|0.6132|41.196|
|2|12 (DEV)|2.1872 [2.1038 ; 2.2681]|0.9164|0.6122|84.830|
|2|16 (CAL)|2.2826 [2.1196 ; 2.4523]|0.8959|0.6107|138.480|
|2|20 (HELD)|2.2086 [2.1319 ; 2.2620]|0.9097|0.6092|205.919|
|3|6 (DEV)|5.5613 [5.3538 ; 5.7539]|0.6427|0.4922|49.371|
|3|8 (DEV)|5.4637 [5.1270 ; 5.8035]|0.6433|0.4850|88.750|
|3|10 (CAL)|5.4767 [5.2746 ; 5.6580]|0.6423|0.4837|138.744|
|3|12 (HELD)|5.0678 [4.7739 ; 5.3835]|0.6630|0.4924|208.529|
|4|4 (DEV)|8.8263 [8.3033 ; 9.5957]|0.6045|0.3930|34.235|
|4|6 (DEV)|6.6595 [6.4494 ; 6.8148]|0.6481|0.3916|89.308|
|4|8 (CAL)|6.1363 [5.7591 ; 6.5701]|0.6492|0.3633|160.592|
|4|10 (HELD)|5.9129 [4.9520 ; 6.9879]|0.6550|0.3628|262.129|
|5|4 (DEV)|9.2407 [8.3250 ; 10.4066]|0.6373|0.3239|54.158|
|5|5 (DEV)|5.8898 [5.1245 ; 7.0117]|0.6976|0.3244|100.157|
|5|6 (CAL)|4.7891 [3.5139 ; 6.8428]|0.7327|0.3371|164.869|
|5|7 (HELD)|4.2834 [3.7160 ; 5.3692]|0.7258|0.2876|220.858|

Le couplage 2D tend à être stable aux échelles testées ; en 3D la diminution HELD est modeste. En 4D le couplage décroît (8,8263 → 5,9129) **alors même que TLog(D=4)=0** ; en 5D la décroissance est aussi observée (9,2407 → 4,2834). Les dimensions supérieures ont une plus grande croissance de ξ/L sous PBC et les IC se chevauchent sur plusieurs tailles. Deux comportements à décroissance ne constituent pas une démonstration spécifique du logarithme, ni du flot différentiel de Bernoulli, ni de la référence 4 à eux seuls. Les petites tailles et la variable dangereusement non pertinente au-dessus de 4 imposent une prudence particulière. Le protocole ne distingue pas, sans tests B, une loi de puissance, logarithmique, constante ou autre paramétrisation à partir des comparateurs. Ne pas identifier la trajectoire Wolff en temps algorithme à l'évolution u(b). Aucune estimation des 29 mesures n'est utilisée ici pour définir D.

## Conditions de qualification
184/192 chaînes satisfont leurs propres gates ESS et positivité ; 45/48 cellules passent les critères gelés (DEV 24/24, CAL 11/12, HELD 10/12). Toutes les 16 cellules β=βc passent la qualification (pas une preuve de convergence thermodynamique). Les 3 cellules non qualifiées sont toutes à β/βc=0,97 (haute température) :

|D|L|Split|Motif de refus|
|---:|---:|---|---|
|5|6|CAL|ESS_E minimum 28,28 <30|
|4|10|HELD|ESS_E 21,02; 175/256 bootstrap u,ξ>0 (68,4%); CI g₄ [−22,94;57,92]|
|5|7|HELD|ESS_E 10,64; ESS_S 24,27; 162/256 bootstrap valides (63,3%); CI g₄ [−126,63;82,52]|

Aucun point ni chaîne non conforme supprimé. Refus répertoriés dans `summary.csv`, `aggregate.csv`. Les fluctuations d'un modèle à haute température à grand N donnent des cumulants quartiques faibles et des clusters Wolff petits ; le nombre fixé de clusters ne garantit pas une cadence de mélange uniforme sur les dimensions. Split-Rhat, ESS et CI à peu de chaînes sont des diagnostics, non une preuve de mélange; c'est aussi un témoin direct contre l'acceptation d'un couplage positif plug-in sans incertitude. Les taux de refus sont descriptifs de cette campagne, pas des taux d'erreur populationnels.

## Reproductibilité vérifiée
Le simulateur C++ génère une série CSV par chaîne. E, M et sommes par couche axiale entiers contrôlés par recalcul à l'initialisation, en fin de burn-in puis 9 fois par chaîne (début + tous les 128 + fin). Les observations sont écrites atomiquement après réussite du processus. Un audit Python séparé ne réimporte ni simulateur, ni run.py, ni V3.4.2 : vérifie les 196 608 lignes (bornes et congruences énergétiques/magnétiques, indices et hashes), recalcule 1680 moments, 1680 observables physiques, 576 ESS par autocorrélation directe (pas FFT), 144 split-Rhat et 12288 rééchantillonnages de chaînes ; gates reproduits 192/192 et 48/48. Rejeu à l'octet près des 3 chaînes sentinelles préfixées dans le protocole : 2D DEV hot, 3D CAL critique, 5D HELD cold. Ce n'est pas une réplication avec nouvelles graines ni une garantie bit-identique entre différentes versions de compilateur/libm.

Construire et exécuter (dans un espace vierge si l'on veut vraiment regénérer, `run.py` reprend les fichiers bruts déjà complets) :
```sh
g++ -O3 -std=c++17 -Wall -Wextra ising.cpp -o ising
python run.py --plan
sha256sum -c PRE_EXECUTION.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --split DEV --workers 4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --split CAL --workers 4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --split HELD --workers 4
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run.py --combine --replay
OPENBLAS_NUM_THREADS=1 python audit.py
sha256sum -c MANIFEST.sha256
```
Voir sources primaires et convention physique dans `PROTOCOL_A.md`. Les trajectoires publiques sont simulations du modèle, pas séries observées chez des individus.

## Suite
Référence 4 : distinguer choix d'un schéma de renormalisation propre à Ising (ou sa classe d'universalité), test prédictif hors taille et relation TLog. Afin de confirmer spécifiquement le logarithme : étendre les tailles (notamment 4D), mesurer davantage de chaînes indépendantes et comparer une forme marginale à des concurrents puissance/corrections de taille, sans régler sur HELD. Pour observer de véritables transitions, il faudrait des β et tailles plus denses avec support métrologique, pas traiter les trois labels de contrôle comme vérité d'une transition instantanée. Les flux E/M/S sont complémentaires en observation, mais les métriques issues d'elles ne sont pas des acquisitions indépendantes.
