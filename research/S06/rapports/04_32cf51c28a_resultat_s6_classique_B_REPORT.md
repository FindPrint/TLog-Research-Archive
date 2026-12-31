# F25-S6B — contrôle correctif indépendant du non-mélange Wolff
Après constat du défaut physique dans S6 (burn 1024 insuffisant après initialisation aléatoire), une campagne séparée a été gelée avant résultats: L152, T2.265 Wolff, 32 nouvelles graines, 16 initialisations aléatoires et 16 alignées, burn fixe 8192, soit huit fois S6 (25,35 s de collecte, 4 workers). Aucun résultat S6 n'est modifié; mêmes paramètres et caractéristiques S5, aucune exclusion ni refit.

## Contrôle physique préenregistré
Écart aligné−aléatoire et IC95% Welch:
- E/N: −1.42937 vs −1.42849, Δ=.000887, IC[−.016247,.018022], contenu dans ±.03.
- |M|/N: .576264 vs .546080, Δ=−.030184, IC[−.125133,.064765], **non contenu** dans ±.10.
- Domaine maximal: .778063 vs .764275, Δ=−.013788, IC[−.068506,.040930], contenu dans ±.10.
 
La différence majeure d'énergie à burn1024 disparaît et les valeurs sont cohérentes avec l'ordre de grandeur attendu. Toutefois la porte physique conjointe ne passe pas (intervalle de |M| trop large): **inconclusif**, non preuve de non-équivalence, ni validation de l'équilibre. Échantillon limité, pas de trajectoires pour ESS. Les moyennes d'énergie ne suffisent jamais à démontrer le mélange.

## Modèle prédictif S5 gelé
Toutes32 retenues. Domaine cible [.5930,.8614]. RMSE stride .0076962, marginal .0088876, cross .0081994, joint .0080608. Gain joint vs cross +1.6897% (IC95% [−10.5223%,+10.7347%]); ΔMSE −2.2527e−6 IC[−1.6557e−5,+1.1663e−5]. Les deux conditions de la porte modèle échouent; 12/32 configurations gagnantes. Stride seul est le plus précis dans ce banc. Par initialisation, gain −2.60% aléatoire et +4.81% aligné (descriptif). Aucune confirmation prédictive après échauffement accru, même avant d'exiger une équivalence physique plus précise. Ceci est une réplication focale limitée et non une preuve de l'inutilité universelle des informations jointes.

## Audit
32/32 hashes et contrôles énergie/aimantation/bonds, deux rejeux bruts et caractéristiques exacts (un de chaque initialisation). Tous modèles, sorties, brutes, critères, intervalles et graines conservés. Prochaine étape: MCMC qualification indépendante avec trajectoires, Rhat/ESS/initialisations et burn fixé avant test, puis réplication multi-tailles équilibrée. Ne pas changer rétroactivement la conclusion numérique S6 ni revendiquer une phase nouvelle ou validation TLog.
