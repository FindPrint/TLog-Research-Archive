# S27 – contrat d'observation et de support des 29 champs du noyau V2.5.3
Auteur de la théorie : TagPrint / Zackary Drasse-Ménard. Audit de source et logiciel exploratoire. Aucun changement du moteur, aucune nouvelle classe ni validation physique.

## Verdict
**Les 29 valeurs ne reposent pas sur 29 supports statistiques comparables.** n est la longueur nominale de l'observation. Un nombre de points, vecteurs reconstruits, voisins, paires, segments ou fréquences ne mesure pas automatiquement un nombre d'unités indépendantes. Le contrat externe conserve ces différents compteurs, et laisse n_eff_independent=null pour chaque champ. Il ne remplace jamais le n théorique par un pseudo-n_eff.

- 21 fixtures fixées avant calcul, 609 champs, 21/21 égalités exactes entre appel public nu et appel instrumenté. Les entrées et le SHA du moteur restent inchangés.
- 5 cas refusés avant batterie : court (n=19), constant, NaN, Inf, résolution déclarée trop grossière. Tous les 29 champs None, zéro appel de la batterie brute. Les cas admis peuvent néanmoins avoir des indisponibilités internes. Le champ catégoriel non_estimable n'est pas une mesure dimensionnelle.
- Les fonctions de base isolées ont parfois un comportement différent sur constantes ; Sevcik et BoxCounting retournent 1 en interne ; le contrat public ne les appelle pas si la série est constante.
- Le repli R/S interne de Hurst est attribué à Hurst et non au champ R/S direct. L'ancienne trace et son empreinte sont conservées. Les 609 valeurs sont reproduites à l'identique après correction de l'attribution.

## Comptes observés

| Fixture | n | Éligibilité | champs non-None /29 (inclut catégorie) |
|---|---:|---|---:|
| n19 | 19 | insufficient_data | 0 |
| n20 | 20 | ok | 11 |
| n31 | 31 | ok | 13 |
| n32 | 32 | ok | 16 |
| n39 | 39 | ok | 21 |
| n40 | 40 | ok | 22 |
| n63 | 63 | ok | 26 |
| n64 | 64 | ok | 28 |
| n128 | 128 | ok | 27 |
| n640 | 640 | ok | 27 |
| suffix_alt_640 | 640 | ok | 29 |
| constant_128 | 128 | constant | 0 |
| nan_47 | 128 | non_estimable_gap | 0 |
| inf_88 | 128 | non_estimable_gap | 0 |
| zeros_retained | 128 | ok | 28 |
| small_no_resolution | 128 | ok | 24 |
| small_declared | 128 | unresolved_resolution | 0 |
| scaled_1000 | 128 | ok | 27 |
| same_values_dt2 | 128 | ok | 27 |
| decimate_dt2 | 320 | ok | 28 |
| n128_D | 128 | ok | 27 |

### Exemple n=640 (même préfixe 400, suffixe alternatif contrôlé)
Les deux signaux partagent exactement leurs 400 premiers points.

| Quantité | Initial | Suffixe modifié |
|---|---:|---:|
| Tau AMI D2 | 10 | 20 |
| Vecteurs avant cap (m=2) | 630 | 620 |
| Vecteurs après cap (m=2..10) | 400 | 400 |
| Paires positives et hors Theiler (m=2) | 77421 | 74756 |
| Paires positives et hors Theiler (m=10) | 55878 | 29549 |
| Plateau D2 | None | 1.6900677320890503 |
| Points graphe visibilité | 220 | 220 |
| Vecteurs graphe topologique | 180 | 180 |
| SampleEn : n préfixe, A/B | 400, 1201/3156 | 400, 1201/3156 |
| SampleEn : seuil r (normalisation entière) | 0.201132 | 0.119760 |
| SampleEn résultat | 0.96615086 | 0.96615086 |
| MaxLyapunov : tau / candidats | 10 / 350 | 20 / 350 |
| TwoNN ratios valides → gardés | 590 → 531 | 540 → 486 |
| Bins spectraux du fit | 144 | 144 |

La durée nominale et la taille d'entrée n'ont pas changé ; c'est la géométrie reconstruite et ses supports qui changent. SampleEn est numériquement invariant dans ce témoin parce que le seuil est ajusté au préfixe normalisé, pas parce que sa normalisation est indépendante du suffixe. Sa garde absolue peut être influencée dans d'autres situations. Les paires D2 ne constituent pas 77 421 mesures indépendantes.

### Comparaisons descriptives
- n640__suffix_alt_640 : 4/29 égaux exactement, 0 autres proches à tolérance descriptive 1e−10×max(1,|a|,|b|), 25 autres (Higuchi, Katz, Petrosian, Sevcik, BoxCounting, DFA_Dim, PermutationEntropy, CorrelationD2, InformationD1, TwoNN, VisibilityGraph, FisherInfo, LevinaBickel, PCAIntrinsic95, GraphDimension, SpectralBeta, SpectralR2, SpectralDimension, SpectralDimensionBruteInfo, SpectralRegime, Hurst, HurstRS_Raw, MaxLyapunov, MultifractalDeltaAlpha, SingularityFmax).
- n128__same_values_dt2 : 29/29 égaux exactement, 0 autres proches à tolérance descriptive 1e−10×max(1,|a|,|b|), 0 autres (aucun).
- n128__scaled_1000 : 19/29 égaux exactement, 10 autres proches à tolérance descriptive 1e−10×max(1,|a|,|b|), 0 autres (aucun).
- n128__small_no_resolution : 16/29 égaux exactement, 8 autres proches à tolérance descriptive 1e−10×max(1,|a|,|b|), 5 autres (Sevcik, BoxCounting, HurstRS_Raw, MultifractalDeltaAlpha, SingularityFmax).
- n640__decimate_dt2 : 4/29 égaux exactement, 0 autres proches à tolérance descriptive 1e−10×max(1,|a|,|b|), 25 autres (Higuchi, Katz, Petrosian, Sevcik, BoxCounting, DFA_Dim, PermutationEntropy, CorrelationD2, InformationD1, TwoNN, VisibilityGraph, FisherInfo, LevinaBickel, LocalPCA, GraphDimension, LZ76_Witness, SpectralBeta, SpectralR2, SpectralDimensionBruteInfo, Hurst, HurstRS_Raw, SampleEn, MaxLyapunov, MultifractalDeltaAlpha, SingularityFmax).
- n128__n128_D : 29/29 égaux exactement, 0 autres proches à tolérance descriptive 1e−10×max(1,|a|,|b|), 0 autres (aucun).

Changer seulement l'étiquette dt laisse tous les 29 champs inchangés : l'API batterie ne reçoit pas cette information. Décimer la série change le contenu et la cadence. La pente de Lyapunov est par pas d'échantillon ; fréquence spectrale en cycles/échantillon. L'axe de visibilité utilise l'indice du sous-échantillon. Une amplitude ×1e−14 peut passer la garde flottante sans résolution instrumentale tout en activant des gardes absolues locales (Sevcik, BoxCounting, R/S et MFDFA).

## Contrats par champ (source V2.5.3)
registry.json inclut pour chaque fonction les bornes de lignes et SHA du fragment source exact. support_trace.json conserve les valeurs, états, racines de calcul, compteurs observés et comptages de boucle. Les paramètres non observables et le n_eff individuel restent inconnus. Les intervalles de confiance individuels sont absents de la batterie.
### Higuchi (C1)
- **Rôle :** C1 plancher, dimension de courbe heuristique.
- **Support et sélection :** n brut; km=max(4,min(16,n//8)); pour k, m=0..k-1, indices arange(m,n,k); len>=2; moyennes des longueurs, ks effectivement retenus..
- **Gardes :** n>=20; longueur positive finie; >=3 échelles..
- **Normalisation :** _zscore sur tout n; normalisation (n−1)/((len(idx)−1)k²)..
- **Dépendance / limite :** Différences recouvrantes entre k et sous-suites; pas n indépendant..

### Katz (C1)
- **Rôle :** C1 plancher sauf n_obs>200 (témoin conservé), géométrie planaire.
- **Support et sélection :** n et n−1 segments; distance maximale au premier point sur axe d'indice dt=1..
- **Gardes :** n>=10 interne; L,d,a>0; abs(log10(d/a))>1e−12..
- **Normalisation :** _zscore entier; temps=indice, pas cadence physique..
- **Dépendance / limite :** n grand, longueur et diamètre fortement dépendants; exclusion ancre lorsque n_obs>200..

### Petrosian (C1)
- **Rôle :** C1 plancher, proxy de complexité dérivée.
- **Support et sélection :** n−1 différences; enlève signes nuls pour compter transitions entre signes non nuls, mais formule garde n nominal..
- **Gardes :** n>=10; si moins de deux signes non nuls retourne 1 (si fonction appelée); dénominateur non nul..
- **Normalisation :** Aucune standardisation; signe des différences..
- **Dépendance / limite :** Suppression des signes nuls locale, pas suppression de lignes de série; transitions peuvent être espacées..

### Sevcik (C1)
- **Rôle :** C1 plancher, approximation de dimension de courbe.
- **Support et sélection :** n points, n−1 segments; x mis dans carré unité avec pas horizontal 1/(n−1)..
- **Gardes :** n>=10; étendue<=1e−12 retourne 1; L>0..
- **Normalisation :** Min-max amplitude avec seuil absolu d'étendue..
- **Dépendance / limite :** Support complet mais sensible à l'unité d'amplitude via garde; pas de temps réel..

### BoxCounting (C1)
- **Rôle :** C1 plancher, pente d'occupation de boîtes.
- **Support et sélection :** n points normalisés; tailles distinctes geomspace(4,max(8,n//4),8) entières; comptage cases occupées..
- **Gardes :** n>=20; étendue<=1e−12 retourne 1; >=3 échelles..
- **Normalisation :** Min-max amplitude et axe indice dans [0,1]..
- **Dépendance / limite :** Échelles imbricables et observation répétée, pas de CI individuel..

### DFA_Dim (C1)
- **Rôle :** C1 plancher, proxy dimension via exposant DFA sous hypothèses fGn/fBm.
- **Support et sélection :** n; série intégrée centrée; pour w unique géométrique 4..max(8,n//4), 12 candidats; segments floor(n/w), reste n%w non utilisé par échelle (mais moyenne globale utilise n); échelles fit réelles..
- **Gardes :** n>=32; chaque w >=4, >=2 segments; fluctuation positive finie, >=3 échelles; H clamp [0,01;0,99]; d=2−H..
- **Normalisation :** Centrage puis cumul; tendance linéaire segment; pas zscore préalable..
- **Dépendance / limite :** Partage dfa_alpha avec Hurst; échelles et segments pas indépendants; hypothèses physiques non établies..

### PermutationEntropy (C1)
- **Rôle :** C1 témoin séquentiel, non dimension.
- **Support et sélection :** ordre3, retard1; n−2 triplets contigus; comptage motifs puis Shannon/log(3!)..
- **Gardes :** n>=ordre*retard+5; clamp [0,1]..
- **Normalisation :** Rangs argsort; égalités selon comportement argsort, pas de politique explicite de ties..
- **Dépendance / limite :** Fenêtres se recouvrent; n−2 motifs non indépendants..

### CorrelationD2 (C2)
- **Rôle :** C2 dimension corrélation conditionnelle, plateau distinct du soutien.
- **Support et sélection :** n zscore; m=2..10, tau AMI; V=n−(m−1)tau si n>span+2, sinon 0; cap400 vecteurs répartis; distance entre starts>span, distance>1e−12; comptage paires et grille 120 rayons A2 ou 100 D; plateau..
- **Gardes :** >=24 vecteurs; >=200 paires positives; A2 >=15 rayons valides, fenêtres locales>=5 points, >=4 pentes; stabilité pente>0,2 et variation<=0,15 sur >=4; D >=8 points C∈[0,02;0,25]; plateau >=3 m contigus variation<=0,25, borne 2log10(n nominal), rejette m0>=8 et d>=0,78 m0; sinon None..
- **Normalisation :** _zscore entier; distances Euclide; Theiler=(m−1)tau..
- **Dépendance / limite :** Paires partagent des vecteurs, vecteurs se recouvrent; cap/paires ≠ n_eff; D2 Voie2 distinct (m14, cap600) et bootstrap/nuls cap300..

### InformationD1 (C2)
- **Rôle :** C2 soutien HL, pente entropie de boîtes phase.
- **Support et sélection :** n zscore; choix m cible4, tau AMI; V vecteurs; huit eps geomspace 0,15..1,5; cellules floor(mat/eps), entropie..
- **Gardes :** >=30 vecteurs; H>0 finie, >=3 échelles..
- **Normalisation :** _zscore entier, embedding et boîtes..
- **Dépendance / limite :** Entropies sur mêmes vecteurs et échelles; dépendance par chevauchement..

### TwoNN (C2)
- **Rôle :** C2 soutien HL, également témoin C3 non linéaire.
- **Support et sélection :** n zscore; m cible6, V vecteurs; requête k=3 (self+r1+r2), r1>1e−12 r2>r1; N_orig ratios valides; tri, garde max(10,round(.9*N_orig)); F=i/(N_orig+1)..
- **Gardes :** >=20 vecteurs, >=15 ratios valides; dénominateur régression>1e−12, d>0..
- **Normalisation :** _zscore entier; ratios des distances et régression log..
- **Dépendance / limite :** Voisins partagés, aucune exclusion temporelle spécifique ici; N_keep pas n_eff..

### VisibilityGraph (C2)
- **Rôle :** C2 soutien HL, proxy topologique de queue degré.
- **Support et sélection :** n, si n>220 sélection indices linspace(0,n−1,220).astype(int); graphe visibilité naturel sur les m indices de prélèvement (j−i), degrés positifs, CCDF par degrés distincts..
- **Gardes :** n>=20; >=10 degrés positifs, >=3 degrés distincts; pente clamp [0,5;10]..
- **Normalisation :** Pas zscore; pente selon index du sous-échantillon..
- **Dépendance / limite :** Prélèvement transversal, j−i n'est pas temps d'origine; degré dépend de tous les autres points; proxy non dimension absolue..

### FisherInfo (C2)
- **Rôle :** C2 témoin, information discrète de densité, non dimension.
- **Support et sélection :** zscore n; 16 bins densité puis normalisation histogramme; 15 différences adjacentes sqrt(p)..
- **Gardes :** n>=20 interne; dénominateur sum(hist)>0 sinon 1..
- **Normalisation :** _zscore entier, histogramme renormalisé..
- **Dépendance / limite :** Comptes de bins soumis à n et corrélation; pas de signal causal/échelle physique..

### LevinaBickel (C3)
- **Rôle :** C3 local non linéaire et ancre primaire.
- **Support et sélection :** n zscore; m cible8, V vecteurs; k10 voisins hors self, kk=min(k,V−2); r1,rk>1e−12; moyennes logs k−1 ratios et filtre inv_d>1e−12; médiane..
- **Gardes :** V>=max(20,k+3); >=10 voisins d'origine valides; >=5 inv_d positifs; logs ratio clip 1+1e−12..
- **Normalisation :** _zscore entier; distance Euclide..
- **Dépendance / limite :** Voisinages recouvrants, pas de Theiler dans ce calcul; ancre ne garantit pas divergence physique..

### PCAIntrinsic95 (C3)
- **Rôle :** C3 sous-ancre linéaire globale HL.
- **Support et sélection :** n zscore; m cible8, V vecteurs; SVD centrée et cumul énergie s², nombre composantes pour 95%..
- **Gardes :** V>=10, m>=2, énergie>1e−12..
- **Normalisation :** _zscore entier puis centrage du nuage..
- **Dépendance / limite :** Vecteurs recouvrants, seuil 95% heuristique; nombre de composantes, pas dimension intrinsèque garantie..

### LocalPCA (C3)
- **Rôle :** C3 sous-ancre linéaire globale HL.
- **Support et sélection :** n zscore; m cible8, V; kk=min(24,V−1) voisins (requête inclut centre); jusqu'à30 centres régulièrement répartis; SVD chaque voisinage et médiane dimensions valides..
- **Gardes :** V>=max(40,k+2); énergie locale>1e−12; au moins un voisinage valide..
- **Normalisation :** _zscore entier puis centrage local..
- **Dépendance / limite :** Centres et voisinages recouvrants, nombre de composantes à 95%, pas n_eff..

### GraphDimension (C3)
- **Rôle :** C3 sous-ancre topologique.
- **Support et sélection :** n zscore; m cible6, V>=30; max180 vecteurs linspace; rayon=1,6×médiane distances voisins hors self (requête k=min(8,Vcap−1)); BFS 10 sources max, profondeur6; shells cumulés h=1..5..
- **Gardes :** Rayon>1e−12; >=3 h avec groupe >1 par source, au moins une pente..
- **Normalisation :** _zscore entier; rayon data-dépendant..
- **Dépendance / limite :** Mêmes points/graphes, sources et voisins chevauchent; proxy topologique..

### MFA_Dim (C3)
- **Rôle :** C3 sous-ancre linéaire globale HL, mélange simplifié.
- **Support et sélection :** n zscore; m cible6, V; SVD globale proj PC1; 3 groupes quantiles déterministes avec dernier bord inclus; SVD sur chaque groupe, médiane dimensions valides..
- **Gardes :** V>=45; groupe>=10; énergie>1e−12; au moins un valide..
- **Normalisation :** _zscore entier, centrage global puis local..
- **Dépendance / limite :** Pas de modèle MFA probabiliste ajusté; partition issue des mêmes données..

### LZ76_Witness (C3)
- **Rôle :** C3 témoin algorithmique NON dimension.
- **Support et sélection :** n>=16; chaîne binaire seuil médiane v>=med; nombre phrases c, normalisation c log2(n)/n..
- **Gardes :** n>=16 interne; résultat fini; exceptions capturées par _safe..
- **Normalisation :** Pas zscore; binarisation par médiane et ties=1..
- **Dépendance / limite :** Complexité de chaîne, pas Kolmogorov exact/ni dimension..

### SpectralBeta (C4)
- **Rôle :** C4 témoin pente beta (fit partagé).
- **Support et sélection :** n zscore; periodogram Hann detrend linear, fs implicite 1; fréquences positives jusqu'à0,45×max freqs, PSD>1e−15; bande active si dynamique>5 logs et >=8 actifs; n_points_fit..
- **Gardes :** n>=32; >=8 bins admissibles; pente finie; regime séparé..
- **Normalisation :** _zscore entier puis Hann/detrend; cadence en cycles/échantillon..
- **Dépendance / limite :** Même fit que R2/dimensions/régime; bins non preuves indépendantes..

### SpectralR2 (C4)
- **Rôle :** C4 qualité ajustement log-log (non dimension).
- **Support et sélection :** même support et régression que SpectralBeta; R² de l'ajustement..
- **Gardes :** n>=32 et >=8 bins; ss_tot<=1e−12 donne R²=0..
- **Normalisation :** Identique SpectralBeta..
- **Dépendance / limite :** Même fit, aucune information indépendante supplémentaire..

### SpectralDimension (C4)
- **Rôle :** C4 d_null_spectral conditionnel fBm/power-law.
- **Support et sélection :** même support SpectralBeta; (5−beta)/2 seulement si modèle déclaré applicable..
- **Gardes :** beta entre 1 et3 et R²>=0,50, autres branches donnent None..
- **Normalisation :** Identique SpectralBeta..
- **Dépendance / limite :** Dimension conditionnelle au modèle fBm, pas vérité physique ni ancre de régime..

### SpectralDimensionBruteInfo (C4)
- **Rôle :** C4 valeur brute diagnostique non physique.
- **Support et sélection :** même support SpectralBeta; (5−beta)/2 si beta disponible..
- **Gardes :** beta fini; aucune exigence R² élevée..
- **Normalisation :** Identique SpectralBeta..
- **Dépendance / limite :** Relation algébrique exacte avec beta ; non dimension physique..

### SpectralRegime (C4)
- **Rôle :** C4 champ catégoriel, non numérique.
- **Support et sélection :** même support SpectralBeta; étiquette selon beta et R²..
- **Gardes :** n<32 ou <8 bins → non_estimable; sinon bruit_plat, lisse_exponentiel_ou_periodique, stationnaire_ou_bruit_colore_faible, non_powerlaw_r2_faible, powerlaw_fbm selon branches..
- **Normalisation :** Identique SpectralBeta..
- **Dépendance / limite :** Catégorie du même fit; pas mesure indépendante ni classe fondamentale..

### Hurst (C4)
- **Rôle :** C4 témoin mémoire, exposant conditionnel.
- **Support et sélection :** n; dfa_alpha mêmes segments et échelles que DFA_Dim, H=alpha ou alpha−1 clamp [0,01;0,99]; si DFA None repli Hurst R/S..
- **Gardes :** DFA>=32 et >=3 échelles; si indisponible R/S requiert n>=40 et >=3 échelles valides..
- **Normalisation :** DFA centrage cumul detrend; R/S brut..
- **Dépendance / limite :** Redondance algébrique exacte H=2−DFA_Dim quand DFA valide; repli distinct; mémoire pas dimension..

### HurstRS_Raw (C4)
- **Rôle :** C4 témoin R/S classique, biais sur fBm intégré.
- **Support et sélection :** n>=40; fenêtres géométriques 8..max(16,n//2), 10 distinctes; floor(n/w) segments, reste exclu; sd>1e−12; rapports R/S et moyennes par échelle..
- **Gardes :** >=2 segments potentiels; au moins une valeur valide par échelle; >=3 échelles positives finies..
- **Normalisation :** Centre chaque segment; ratio étendue cumulée/sd, seuil sd absolu..
- **Dépendance / limite :** Échelles chevauchent; biais connu mentionné, pas n_eff..

### SampleEn (C4)
- **Rôle :** C4 témoin entropie échantillon.
- **Support et sélection :** n complet zscore puis prefixe min(n,400); m2, seuil r=.2 sd(prefixe); templates n_used−1 et n_used−2, paires Chebyshev query_pairs (sans Theiler); B,A..
- **Gardes :** n_used>=m+10; r<=1e−12 donne 0; si A ou B nul None..
- **Normalisation :** _zscore avant cap; r calculé sur préfixe..
- **Dépendance / limite :** Suffixe peut influencer normalisation/guard bien que templates préfixes; templates recouvrants et dépendance..

### MaxLyapunov (C4)
- **Rôle :** C4 témoin divergence locale Rosenstein, pente par pas.
- **Support et sélection :** n complet zscore, m cible5/tau; V vecteurs; theiler=max(1,round(tau*m*1/phi)); limit=min(V−15,350), recherche voisins parmi prefixe; k_q=min(limit,max(20,2theiler+5)), starts diff>theiler; suivi jusqu'à15 pas (vecteurs ultérieurs)..
- **Gardes :** V>=50; V−15>theiler+10; >=15 voisins valides; >=10 distances positives par pas, >=4 pas valides..
- **Normalisation :** _zscore entier; distances Euclide, log distances; pente par indice, non par temps physique..
- **Dépendance / limite :** Trajectoires et paires chevauchent; suffixe modifie tau/normalisation; pas de Lyapunov physique par seconde sans dt..

### MultifractalDeltaAlpha (C4)
- **Rôle :** C4 témoin largeur MFDFA simplifiée.
- **Support et sélection :** n complet série cumulée centrée; six q [-3,-2,-1,1,2,3], w géométriques 8..max(16,n//4) huit distincts, >=6, floor(n/w) segments; résidu variance>1e−12, >=2 valides; hq par >=3 échelles; gradient tau_q=q hq−1, largeur alpha..
- **Gardes :** n>=64; >=3 fenêtres; >=2 segments potentiels/valides, fq positif fini; >=4 q valides; Delta_alpha=max(0,max−min)..
- **Normalisation :** Centrage intégré et detrend local, seuil variance absolu..
- **Dépendance / limite :** Même fit que SingularityFmax; échelles et q redondants, pas de spectre certifié..

### SingularityFmax (C4)
- **Rôle :** C4 témoin hauteur maximale MFDFA.
- **Support et sélection :** même support et calcul q,hq,alpha que MultifractalDeltaAlpha; f_alpha=q alpha−tau_q; maximum..
- **Gardes :** Mêmes gardes que DeltaAlpha; valeur finie..
- **Normalisation :** Identique MultifractalDeltaAlpha..
- **Dépendance / limite :** Deux sorties de la même analyse MFDFA; pas une seconde observation indépendante..

## T_log, taille nominale et incertitude
- Voie 1 calcule T_log=(d−4) ln(n nominal), sans IC. La batterie de 29 sorties n'expose pas d'IC individuel. None, 0 et catégorie non_estimable ont des sens distincts.
- Voie 2 expose ess obtenu par somme initiale positive d'autocorrélations de la série entière, avec lag maximal n//4 par défaut. C'est un diagnostic de dépendance d'entrée, pas le n_eff indépendant de chaque champ ni un nombre de vecteurs. Sa résultante travaille avec d−ref et poids d'évidence, pas avec ln(n) par champ.
- D2 de la batterie est m=2..10 cap400. Voie 2 réalise séparément une courbe réelle m=2..14 cap600 ; bootstrap par blocs et IAAFT/permutation cap300 avec le même n nominal pour la borne heuristique de plateau. Quantiles bootstrap conditionnels aux réplications avec plateau. Wilson porte sur fréquences de plateau, non sur les 29 champs.
- Voie2 embedding_vectors_before_cap emploie max(0,n−span). Or Takens renvoie vide si n≤span+2 : un compte calculé de 1 ou 2 ne représente donc pas des vecteurs effectivement retournés (observation statique, sans patch).
- Sans compaction vérifié pour appels directs de batterie sur vecteur 1D comportant NaN/Inf. Cependant load_series CSV saute les rangées totalement vides, alors qu'une cellule vide devient NaN. Si une rangée vide représente une observation manquante, conserver une clé temporelle, cellule NaN ou masque explicite. Ne pas garantir l'ingestion temporelle sans contrat de format.
- C1/C2/C3/C4 n'est pas une preuve que chaque champ mesure le régime nommé. Les témoins, diagnostics de fit et relations algébriques conservent types et provenance.

## Recommandations à falsifier séparément
1. Exposer le contrat externe comme métadonnée de recherche, sans nouveau verdict ; indices, support réel, unité, cadence, couverture et raisons de NA.
2. Tester les contradictions ancre/estimateurs sur supports appariés, avec ablations cap/préfixe/tau/échelle et mêmes réalités latentes. Ne pas confondre support et dynamique.
3. Qualifier indépendance et observation par vérité indépendante et groupes d'observation ; aucun remplacement du n théorique de T_log par un cap/paires n'est justifié ici.
4. Cartographier les champs redondants (DFA/Hurst, spectre, MFDFA) sans les compter comme votes indépendants.
5. Vérifier le contrat CSV/timing, tester un correctif éventuel dans une version distincte. V2.5.3 reste gelée.

## Reproductibilité
Python NumPy/SciPy; exécuter build_registry.py, support_audit.py, summarize.py dans le dossier extrait avec source S26 au chemin relatif. BLAS=1. GEL.sha256 scelle la définition avant tests ; MANIFEST.sha256 vérifie artefacts. Aucun code interne du moteur n'est instrumenté par monkeypatch.
