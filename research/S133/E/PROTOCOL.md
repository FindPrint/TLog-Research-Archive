# S133-E : fenêtres spectrales et marginalité apparente
Gel avant calcul : analyse déterministe des noyaux idéaux, aucune nouvelle réserve physique.
On examine le taux spectral x=c|k|^a, densité x^(h−1), h=D/a (ou H pondéré).
Intégration sur [x_min,x_max], pas de modèle ajusté. Comparer à [0,∞), sans normaliser le spectre (le facteur fixe s'annule dans le rapport).
Grille h={0.5,1,1.5,2,2.5,3,4}; q={0,0.5,1,2}; T={0.125,0.25,0.5,1,2,4,8,16,32}; x_min={0,1/128,1/32,1/8}, x_max={0.5,2,8,32,∞}.
Rapports B_q(2T)/B_q(T), B_q(T)=∫_T^{2T} t^q P(t) dt. Signe exact de q+1−h; seuil instrumental ±0.02 log2 (uniquement diagnostic). Vérifier le cas sans coupure à précision numérique et bornes sur le cas borné; comptabiliser oppositions strictes, marginalités apparentes et masquages de marginalité. Vérification indépendante par quadrature pour sous-grille déterministe, tests de monotonie des rapports quand bornes spectrales changent.
Perspective physique : qualifier préalablement DLS/NSE/SANS de Kelley et al. DOI 10.3389/fphy.2022.866024, sans assimiler corrélateur collectif à probabilité de retour. Statut et limites des sources, pas de téléchargement tiers dans archive.
