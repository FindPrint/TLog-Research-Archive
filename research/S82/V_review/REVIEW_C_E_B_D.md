# S82-V — revue indépendante C, E, B et D

**Statut : vérification indépendante des calculs et des limites, sans nouvel ajustement, sans nouvelle réserve et sans modification des archives expérimentales.** Le relecteur a construit son propre banc S82-A ; ses calculs ne sont pas revendiqués ici comme audités par lui-même. La vérification d'intégrité des cinq archives est séparée de la recomposition scientifique des quatre sous-bancs confiés.

## 1. C — Dispersion sur signaux de terrain

Les 30 fichiers issus des tirs sismiques du site WGHS de Wellington (un seul terrain, six configurations) ont été relus : longueur, SHA Git blob et SHA-256 de lecture exacts. Décodage SEG2 indépendant en octets, métadonnées géométriques et temporelles vérifiées. Recalcul des 360 points spectraux par FFT aux fréquence entières des fenêtres (l'algorithme C utilise une somme de Fourier directe), taper Tukey analytique et cohérence via cosinus/sinus. Maximum d'écart absolu 6,50e−13 ; toutes les décisions de qualification concordent. Les calculs de référence concernent **l'exposant p de dispersion** (ω²∝k^p), non D ou d_c. Ni d géométrique ni une dimension critique ne sont calibrés ici.

Le MCO utilise des équations normales centrées indépendamment de la régression originelle, mêmes poids par tir/configuration. Exposant libre de DEV = 1,8029793869741786, sans hypothèse de D=4. Toutes les prédictions, MAE par point/tir/bande/configuration, masques, gains et critères sont vérifiés. Quelques comptes importants :

| Mesure | DEV | HELD |
|---|---:|---:|
| Configurations admissibles | 3/3 | **2/3** |
| Tirs admissibles (au moins 4 points qualifiés) | 15/15 | 11/15 |
| Points individuels qualifiés | 116/180 | 79/180 |
| Points effectivement utilisés après qualification du tir | 116 | **74** |

Les cinq points qualifiés supplémentaires HELD sont dans des tirs non admissibles. La configuration x=66 m (source signalée bruitée) n'a que 1/5 tir admissible, ce qui est insuffisant. Aucun score groupé équilibré sur les trois configurations HELD n'est estimable. Les 15 tirs et 180 fréquences HELD restent dans les traces. L'admissibilité partielle ne doit pas devenir une réussite.

| MAE log(k), configurations HELD admissibles | x=51 m | x=56 m |
|---|---:|---:|
| référence p=4 | .100905 | .099178 |
| p=2 non dispersif | .024302 | .022117 |
| puissance libre | .018549 | .016217 |
| quadratique | .018761 | .016291 |

La puissance libre améliore les deux groupes admissibles de 81,62%/83,65% contre p=4, mais **aucune méthode ne satisfait le critère descriptif conjoint sur les trois groupes**. Le site, les capteurs, le terrain, la plage fréquentielle sont les mêmes. Pas de groupe de terrain indépendant, pas de généralisation à un autre site, pas de p-value robuste de population. L'interprétation des pics n'identifie pas nécessairement le mode Rayleigh fondamental. Les écarts D entre systèmes, unités et interactions ne peuvent être inférés de cette mesure de dispersion unique. Le test de seuil et toute sélection de meilleur modèle demeurent ceux du protocole; ne pas retitrer cette expérience comme preuve que 4 est ou n'est pas une dimension critique spatiale.

### Provenance et droits (complément vérifié après C)

La source DesignSafe-CI, DOI [10.17603/DS24M6J](https://doi.org/10.17603/DS24M6J), a désormais une vérification supplémentaire : l'[API officielle DataCite](https://api.datacite.org/dois/10.17603/DS24M6J) renvoie le titre et le DOI exacts, 2018, type Dataset/Project et `rightsList` **ODC-BY 1.0** ([licence](http://opendatacommons.org/licenses/by/1-0/)). La réponse sélectionnée sans données de contact est conservée dans `C_source_rights_datacite.json`. Cela complète la note historique de C qui n'avait pas confirmé cette licence distinctement lors du calcul. Il s'agit d'une métadonnée de droits de projet/données, pas d'un audit juridique individualisé de chaque fichier ou d'une autorisation de diffuser d'autres éléments. Le code [SWprocess GPLv3+](https://swprocess.readthedocs.io/en/latest/license.html) et l'[article d'origine](https://link.springer.com/article/10.1007/s10950-021-10035-y) (CC-BY 4.0) ne doivent pas être confondus avec les droits de la base primaire. Le dépôt épinglé et le DOI permettent la reproduction. Pas de fichiers bruts, notebook tiers, fiche de terrain ni données de contact dans l'archive publique C; seules mesures physiques dérivées et métadonnées nécessaires. La vérification de la licence ne change pas cette décision de non-redistribution des données brutes.

## 2. E — identifiabilité exacte

Les 9 témoins E ont été reproduits indépendamment, à l'aide de déterminants rationnels et de la règle de Cramer plutôt que le calcul RREF du script E. Référence identifiable 7/2 sur un plan de rang 3 ; une dimension déclarée unique ou la confusion parfaite u∝D font perdre un rang. Tous les aliases d'interception et de translation sont vérifiés. Référence apparente en présence d'un couplage caché = 86/21, malgré un ajustement exact. La convention d'unités u→100u, ℓ→2ℓ exige c→c/2, a→a/200, r inchangé. Le cas marginal D=r donne T canonique=0 mais T_obs≈.314576. Un plan quasi-colinéaire construit donne 21/5 au lieu de 7/2 avec perturbation 1e−8 ; ce n'est pas une preuve que tous les plans souffrent de ce biais, seulement qu'aucune borne universelle ne résulte de la pleine dimension algébrique du plan.

**Précision sur E6 :** le protocole mentionne un coefficient du second couplage dépendant de D, alors que le témoin effectivement calculé emploie v=q u avec q constant. Il est néanmoins un contre-exemple exact suffisant : le couplage caché proportionnel peut absorber le même intercept et induire une référence fausse. Ne pas présenter ce témoin comme un test de la dynamique complète d'un second couplage indépendant ou de sa dépendance à D.

### Note postérieure à A

L'interprétation mathématique de la note `NOTE_POST_A.md` est exacte. Dans le modèle scalaire, un nul constant u=u0 peut être représenté par D=r−a u0/c, même en l'absence de mesure physique de D. Par exemple u0=1/5, c=3/5, r=7/2, a=2/3 donnent D=59/18 et le membre droit vaut exactement zéro. Ce calcul est une identité rationnelle indépendante, pas une nouvelle porte postérieure. Il motive une intervention/observation complémentaire, sans certifier causalité ni expliquer automatiquement les performances d'un autre système.

Le contrôle combiné C/E effectue **25 844 assertions** sur archives et calculs. Les données physiques originales ne sont pas copiées dans V.

## 3. B — géométrie, 29 champs et familles

Révision indépendante ciblée des 90 groupes réservés (D=3 et 5 réservés, tore nouveau et géométries DEV ; le D déclaré et couplage appartiennent au générateur). Recalcul des pentes globales sur log-u observées, des prédictions des références fixes et libres, des six contrastes individuels de porte, IC par groupe et tests de permutations avec seeds gelées. Holm reproduit exactement. Les sept décisions correspondent aux critères :

| Porte | Gain (MAE) | Décision |
|---|---:|---|
| G1 géométrie calibrée vs brute | −.067024 | Non |
| G2 géométrie + référence libre vs famille moyenne | +.608232 | Oui |
| G3 r=4 vs rival fixe DEV | +.428351 | **Non** |
| G4 référence libre vs 4 commun (canonical) | +.429456 | Oui |
| G5 +29 sur géométrie | −.163412 | Non |
| G6 H8 vs H4 | +.036219 | Non |
| G7 C7 nul i.i.d. gaussien | 1/64 FA (Wilson supérieur .083341) | Oui |

La porte G3 échoue parce que le sous-groupe du tore nouveau **a un gain négatif −.278317** même si gain agrégé, IC et p Holm au seuil sont favorables. Les contrastes G2 et G4 passent dans le générateur canonique; ne prouvent pas une relation physique reliant le flot géométrique et la dynamique. G7 ne qualifie que le nul i.i.d. gaussien. H8 n'est ni supérieur de manière robuste ni validé comme taxonomie ; les quatre ancres et familles de la théorie originale restent intactes. Les sorties brutes ne doivent pas être forcées à une moyenne.

## 4. D — multi-horizon, biais et défaut de normalisation R0

Recalcul indépendant des 29 808 prédictions/futurs déclarés, gains, IC, sous-familles et gates. Les 4 416 vues ne constituent pas des groupes indépendants. Les 368 identités incluent 24 paires à histoires égales où la même entrée a deux vérités futures distinctes (2 et 6). 864/864 comparaisons de prédictions exactement identiques; elles vérifient un refus de fuite, non une solution à la prédiction. G1 (dimension simulée nominale stable) passe, MAE libre .002503 vs meilleur fixe .163853. G2 échoue au transfert d'interaction (MAE libre 1,880707, seuil .25). G3 0/9 duels, G4 échec du contrôle C7 (13/160 faux positifs, borne haute Wilson .134040 malgré 39/40 mélanges détectés). G5 72/72 corruptions déclarées refusées, et 160/160 propres admises; mais biais latent 37/40 groupes admis par C7+C8, erreur 1,250521. G6 alias réussi. **3/6, sans adoption**.

### Défaut identifié par cette revue, diagnostic post-HELD conservé séparément

Le programme gelé D R0 calcule `obs=d.mean()` puis compare `signs @ d >= obs`. `signs @ d` est une somme, contrairement à `obs`; ce test de signes permutation compare donc des échelles inconsistantes. L'audit D d'origine recalcule Holm à partir des valeurs p sauvegardées, mais ne recalcule pas ce test de signes brut. Cette revue reproduit le défaut R0 sans modifier ses fichiers et calcule séparément un diagnostic **R1 post-HELD**, avec les mêmes 9999 tirages, seeds, contrastes de MAE, modèles, groupes, intervalles et seuils. La correction est `(signs @ d)/len(d) >= d.mean() - 1e-15`. Aucune requalification ni re-sélection n'est introduite. Les 18 cellules R0/R1 sont dans `review_B_D.json`.

| W→H, méthode | Gain MAE | p R0 (incorrecte) | p R1 | Holm R1 |
|---|---:|---:|---:|---:|
| 64→256, ExtraTrees | .044228 | .4952 | .0061 | .1098 |
| 64→64, ExtraTrees | .025442 | .4908 | .0066 | .1122 |
| 256→64, ExtraTrees | .034303 | .4963 | .0109 | .1744 |

Le maximum des 18 gains demeure .044228, inférieur au seuil préfixé .10. Aucun p ajusté R1 n'est significatif (plus petit .1098). Tous les duels G3 restent négatifs et le bilan général ne change pas. Les p-values R0 ne sont **pas valides pour interprétation statistique** ; le diagnostic R1 est postérieur, déterministe, sans nouveau test et sans réajustement. Préserver R0 et l'annexe R1 distincts. Aucun résultat de modèle ni réserve effacé.

Le contrôle combiné B/D a reproduit **32 768 assertions**. Cette revue est plus ciblée que les contrôles de chaque agent ; elle complète sans les remplacer et conserve les erreurs observées.

## Rejeu

Dans l'arborescence `s82/` avec les sous-dossiers C, E, B, D à côté de V, `python V/review_C_E.py --fetch-public` et `python V/review_B_D.py` reproduisent la synthèse. Sans l'option `--fetch-public`, C ne relit que les fichiers bruts publics déjà téléchargés localement. Le téléchargement éventuel ne réécrit pas les archives; vérification des hashes obligatoires. Aucun nouveau groupe HELD généré et aucune étude physique effectuée.

### Vérification finale des archives

Les cinq ZIP publics finaux A, B, C, D-R1 et E totalisent 123 entrées, 118 empreintes internes et CRC exacts, sans doublons de chemins ni traversée de répertoires. Le ZIP D-R0 local initial a également été relu : **35/35 entrées préservées à l'octet près dans D-R1**, y compris les trois chemins renommés `MANIFEST.sha256`→`MANIFEST_R0.sha256`, `REPORT_S82_D.md`→`REPORT_S82_D_R0.md`, `REPLAY.md`→`REPLAY_R0.md`; 34/34 hashes du manifeste R0. Les 18 corrections p et Holm du diagnostic indépendant V concordent exactement avec l'annexe R1 de D (voir `D_R1_crosscheck.json`). Le ZIP R0 n'a pas besoin d'être publié en doublon puisque sa totalité est vérifiable dans R1. `verify_archives.py` produit les hashes externes et contrôle ces preuves sans extraction; la comparaison intégrale contre le ZIP R0 est exécutée si celui-ci est disponible, sinon les hashes mappés restent vérifiables dans R1. Les preuves C et V ne contiennent aucune donnée individuelle humaine ni fichier brut de terrain.
