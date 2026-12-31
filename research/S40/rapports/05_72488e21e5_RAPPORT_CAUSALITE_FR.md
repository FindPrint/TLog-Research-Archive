# S40 — audit indépendant causal et prédictif

## Statut des originaux
V2.5.4 inchangé, SHA-256 `631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67`. Le Blackbox original reste inchangé, SHA-256 `3cca2d52173c244017ac0bb65870425620dcff3f282f838f641bd24d8e69ccb1`. Les tests de l'outil universel --verify et --selftest-fast sont rejoués (11/11 rapides). S40 R1 est une révision rejetée, SHA-256 `16b9e11ebe13bae2b159c54b5c717908f255a16b2e62c882c1ac8f6bddcd626d`. Le premier correctif contient un masque de redondance mal placé dans la distance et échoue en dimension 2. S40 R2 `852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1` déplace ce masque dans le bloc approprié, sans retoucher les seuils. R1 et ses résultats sont conservés, non interprétés comme validation ; R2 rejoue les mêmes réserves en tant que réplication après correction logicielle déclarée.

## Contrats causaux
Protocole et scripts sous empreinte : PROTOCOL_S40_ROOT.md, PROTOCOL_FORECAST.md, GEL_PROTOCOL.sha256. 24 trajectoires, 6 par famille. Comparaison de préfixe à 256 points avec deux extensions (suite ordinaire et suffixe modifié seulement). Fenêtre/pas identiques. Les dates historiques sont des débuts d'alerte, celles de R2 sont des confirmations. Le test vérifie l'invariance de l'alerte déjà évaluée dans chaque contrat, et détecte une nouvelle alerte antidatée dans le préfixe. Ce n'est pas une comparaison directe du temps de détection si la sémantique temporelle diffère.

| Test | Blackbox original | R2 |
|---|---:|---:|
| Préfixe perturbé par extension normale : géométrie | 16/24 violations | 0/24 |
| Préfixe perturbé par extension normale : surface | 18/24 | 0/24 |
| Extension modifiée : géométrie | 17/24 | 0/24 |
| Extension modifiée : surface | 18/24 | 0/24 |
| Alerte quelconque sur témoin sans événement AR1/périodique | 8/12 | 6/12 |
| Modification maximale des premières prédictions linéaires | 1,717908 | 0 |
| Modification maximale des premières prédictions géométriques | 1,854260 | 0 |

R2 est qualifié OK sur les 24 préfixes ; aucune violation de préfixe ni fuite de suffixe sur ces bancs. Le taux descriptif de fausses alertes (50 % sur 12 témoins) reste trop élevé ; ce test ne fournit ni calibrage FPR ni preuve de prévision d'une rupture physique. Le facteur logarithmique historique est conservé.

## Identifiabilité
Les 24 paires opposées latent/instrument ont une cible exactement égale, y compris le bruit de mesure apparié. Les deux moteurs produisent des alertes exactement égales pour les deux cibles. Toute décision forcée binaire, déterministe et basée uniquement sur la cible, commet au moins 24 erreurs sur 48 cas équilibrés. Un simple résidu cible–référence complémentaire classe correctement les 48 cas dans ce banc construit (bruit 0,03 ; seuil fixé 0,2). C'est une démonstration dans un modèle connu, pas une loi universelle ni un gain propre à TLog.

## Prédiction à un pas sur données réservées
Six séries indépendantes par famille, 120 cibles par série, 2 880 prévisions. R2, comparateurs à support et unités communs. AR4 ridge et quadratique ajustés sur le passé avec même purge ; persistance utilise le dernier point observé. Normalisation fixée aux 32 premières observations, aucune donnée future. MAE, moyenne des six trajectoires, unités normalisées :

| Famille | AR linéaire R2 | Géométrique R2 | Persistance | Quadratique AR4 |
|---|---:|---:|---:|---:|
| AR1 | 0,64517 | 0,71644 | 0,69173 | 0,65910 |
| AR2 | 0,35711 | 0,45355 | 0,58345 | 0,36429 |
| Hénon bruité | 0,76001 | 0,12495 | 1,28503 | **0,06460** |
| Logistique bruitée | 0,66569 | 0,08091 | 1,35997 | **0,06173** |

Le comparateur AR4 reproduit l'AR linéaire R2 à la précision machine. Les 24 groupes ont 120/120 prévisions exploitables. Le géométrique diminue fortement les erreurs sur les deux systèmes non linéaires, mais le quadratique est plus précis. Sur AR1 et AR2, le géométrique ne bat pas le modèle linéaire. Le critère préétabli de gain de 5 % sur tous les comparateurs/familles échoue. Ne pas confondre une non-linéarité identifiable avec une observable physique inconnue. R1 et R2 ont exactement les mêmes résultats de prévision car la modification R2 touche la distance de nuage et non ce prédicteur préquentiel. Aucun nouveau régime physique adopté.

## Rejeu
Exécuter les scripts avec une empreinte attendue, les sorties JSON sont conservées :
```sh
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python check_temporal.py /chemin/Tlog_Blackbox_S40_R2.py --expected-sha 852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1
python check_forecast.py /chemin/Tlog_Blackbox_S40_R2.py --expected-sha 852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1
python forecast_comparison.py /chemin/Tlog_Blackbox_S40_R2.py --expected-sha 852b271394b57191249e70166bbdaed1e9ea328d55e16ab5b4d462a3bb6a9bb1
```
Les performances sont exploratoires. Les résultats d'indépendance de préfixe démontrent des propriétés logicielles observées sur les cas sélectionnés, non la causalité physique.
