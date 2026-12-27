# S69-V — revue indépendante des cinq campagnes
Périmètre A–E complet. Le socle V3.2.5 reste octet-identique SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc; D conserve son V3.2.4 gelé. Vérification CRC, manifestes, gels et recalculs indépendants détaillés dans les cinq rapports. Les plans déclarent leurs propres gels temporels; les empreintes actuelles ne certifient pas l'horodatage externe. Données synthétiques, aucune donnée individuelle ni source de données tierce à redistribuer. Aucun script de modèle pickle exécuté.
| Campagne | Vérification indépendante principale | Résultat |
|---|---|---|
| A | 64 fichiers; 48 groupes/1440 batteries, 2088 rangs groupe-champ, 41760 champs, aliases, un groupe rejoué | zéro alerte globale mais résolution/puissance insuffisante, aucune adoption |
| B | 184 fichiers; 140 groupes, 70 cellules exactitude,1050 réf,84 contrastes; rejeux 4+2,2 calibrages+2 scores | dimension ≠ dynamique; résultats reproduits, aucun nouveau régime |
| C | 15 fichiers; 148 modèles OLS,30240 facteurs,135 poids,5 fichiers rejoués | 12/12 loi construite; 0/60 observation OU; ne pas généraliser |
| D | 624 fichiers (six volumes + complet), 251 gel; 216 HELD,32 contrastes,24 alias,4 groupes/16 batteries rejoués | 0/3 gates, géométrie non qualifiée; reproduit |
| E | 18 fichiers; 288 cibles,126 modèles reconstruits, 126 cellules et 4 duels, 72 batteries rejouées | 0/4 gates, aucune adoption |
## Réserves et limites importantes
- A : rang global discret saturé, p minimale .30; pas de certification FPR ni puissance.
- B : tri/bruit/projection comparent au seuil de permutation DEV (pas leur propre nul). Exactitude d'une mesure géométrique finie n'est pas validation de stabilité/chaos.
- C : collisions de graines inter-banques loi_DEV–OU_DEV 36, loi_DEV–OU_HELD 18, loi_HELD–OU_HELD 24; splits intrabanque disjoints, réponse OU indépendante et modèles séparés; aucune fuite de prédiction démontrée, mais pas d'indépendance entre banques à revendiquer.
- D : stress λ0 orthogonal, non IID, écart préspécifié secondaire; OOF résiduel DEV non emboîté, risque d'optimisme de faisabilité, sans labels HELD utilisés; P3 d complète sur FIT. Mesures et budgets simulés, pas de validation matérielle.
- E : observations simulées, groupes distincts par namespace; capteurs comparés à coût égal par bras mais nombre de lectures varie selon fenêtre. Test de signe suppose symétrie. Aucun passage de gate.
Les analyses de données réservées et leurs répétitions à mêmes graines sont contrôles de reproductibilité, pas nouveaux échantillons indépendants. Aucune méthode nouvelle validée par S69-V. Les résultats négatifs restent complets.
Manifest interne de ce dossier porte uniquement sur scripts et preuves indépendantes; les répertoires temporaires d'extraction/rejeu ne sont pas redistribués. Les chemins attendus des scripts correspondent aux répertoires d'archives d'origine, à l'intérieur du dossier de recherche.
