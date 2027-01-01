# S116-B — Moments du retour local, horizon fini et support borné

## Contrat préalable

Ce volet est mathématique et synthétique uniquement. Il étend S115, qui a démontré pour le retour homogène continu (P(0,t)\propto t^{-D/a}e^{-\lambda t}) la marginalité (D_c=a(p+1)) du moment d'ordre p sur horizon infini. Il ne modifie ni la théorie originale ni le moteur. Hypothèses déclarées : D spatial entier, a exposant de transport connu, λ retour connu indépendamment ; aucune dimension physique inférée d'un champ empirique du monolithe.

Comparer sur les mêmes systèmes les moments p=0,1,2, D=1,…,10, a=.5,1,1.5,2. Échelle t0=1, fenêtre T temporelle, rapport b=2, n échantillons distinct de T ; transport homogène κ=1 en unités choisies. Poser B=p+1−D/a. 

### 1 — Horizon fini
- Comparer l'intégrale I(r,W)=∫₁^W t^(B−1)e^(−rt)dt à J(W)=∫₁^W t^(B−1)dt. W=2,16,256,4096, et r=0,10⁻⁴,.01,.1. Tester la borne élémentaire e^(−rW)J≤I≤e^(−r)J, et la limite r→0 à W fixe. Calcul indépendant : quadrature adaptative et quadrature Gauss-Legendre en logarithme.
- Bandes disjointes [T,2T] et [2T,4T], T=1,4,16,64,256,1024, λ=.0001,.01,.1. Estimer B par le rapport des moments de bande. Sans correction de λ, vérifier analytiquement B−2λT/ln2 ≤ B_brut ≤ B−λT/ln2. Une correction indépendante exacte e^(λt) rétablit B. Ne jamais déduire λ de ce même rapport.
- Tester bornes d'erreurs conjointes avec λ_cal−λ=±.1λ, erreur relative instrumentale uniforme de chaque bande ≤1 et 5 %, extrêmes indépendant +ε/−ε et −ε/+ε. Intervalles centrés sur pente mesurée, demi-largeur (2|δ|max T + ln((1+ε)/(1−ε)))/ln2. Classer power/log side/finite seulement si signe de B est séparé de zéro, sinon indéterminé ; une borne contenant zéro ne prouve pas la marginalité. Aucun ajustement des seuils.

### 2 — Lattice périodique et horizon de lecture
Utiliser un générateur séparable sur tore discret de L points par axe (L=16,64,256 ; pas h=1), avec spectre en 1D ω_j=[4 sin²(πj/L)]^(a/2), κ=1 ; en D dimensions somme des spectres (pour a=2, marche de diffusion standard ; réflexion anisotrope pour a≠2, distincte d'un générateur isotrope fractionnaire). Le noyau de retour diagonal est q_L(t)^D, q_L(t)=L⁻¹∑exp(−tω_j). L'extinction e^(−λt) indépendante s'annule avec correction exacte ; le calcul porte sur les moments compensés. T=1,4,16,64,256,1024,4096,16384,65536. Relier B_hat aux limites de temps : court terme discret, intermédiaire éventuel de diffusion, plateau spatial. Ne pas calibrer un seuil de 4 par ajustement.
- Comparer B_hat=(ln M₂−ln M₁)/ln2 (même p) à B et à p+1, seuils descriptifs fixés d'avance : |B_hat−B|≤0,1 ou |B_hat−(p+1)|≤0,1. Vérifier B_hat≤p+1 et B_hat≥p+1−D ln[1+(L−1)e^(−γT)]/ln2, γ=min spectre positif. À L fixé, pour λ=0 l'intégrale infinie diverge pour tout D puisque q_L≥1/L. À λ→0 et horizon infini, son ordre dominant est (L⁻ᴰ Γ(p+1)) λ⁻⁽ᵖ⁺¹⁾. Pour le réseau infini, le noyau séparable asymptotique ∝t^(−D/a) impose les régimes S115 ; l'ordre des limites est donc déterminant. Vérification numérique distincte sur a=2 à L=16 via exponentielle matricielle 1D et quadrature adaptative ; pour chaque profil gaussien calcul avec quadratures doublées (ordre 64/128) et erreur absolue de pente ≤10⁻⁸. 
- Chercher les témoins de fausse marginalité ou fausse divergence même en l'absence de bruit. Rapporter les cas de dimension ≠ référence comparés sans réétiqueter p/a. Ajouter l'alias exact du modèle continuum entre (D=2,a=1) et (D=4,a=2) à même λ et échelle, moment normalisé : les trois moments et leur profil normalisé sont identiques.

Conserver résultats numériques, source, contrat gelé, versions, empreintes SHA256 et rejeu exact. Les résultats ne constituent ni une validation expérimentale ni une certification d'un régime physique universel. Aucun fichier source tiers.
