# S41-I — Ordre des observations et Ising classique / quantique

## Résultat
Énumération exacte de l'Ising classique périodique carré (3×3, 4×4), diagonalisation exacte de l'Ising transverse 1D ouvert (5 et 7 spins), trois températures/champs par taille, quatre jeux indépendants de 128 états tirés dans chaque distribution exacte : 48 jeux, 6 144 états observés. Les tirs sont IID, leur index n'est pas une durée physique. Tirs Z seulement en quantique : aucune inférence d'intrication. Les mêmes 48 jeux sont analysés dans deux ordres, l'ordre aléatoire original et le tri conjoint artificiel par aimantation absolue. Chaque ligne conjointe et toutes les distributions empiriques, moyennes et corrélations restent inchangées en arithmétique exacte ; les valeurs physiques de référence sont calculées sans échantillonnage. Les deux flux donnent 96 comparaisons appariées, 192 batteries complètes, F1 et quatre diagnostics chacune. Les 96 comparaisons ne sont pas des réplications indépendantes (deux flux d'un même jeu).

| Système | Taille | T_log F1 modifié | Δ champs numériques | Changements de disponibilité | Nombre de diagnostics positifs différent |
|---|---:|---:|---:|---:|---:|
| Classique | 3×3 | 24/24 | 534/562 | 77 | 22/24 |
| Classique | 4×4 | 24/24 | 550/577 | 67 | 24/24 |
| Quantique | 5 | 24/24 | 530/579 | 62 | 23/24 |
| Quantique | 7 | 24/24 | 530/579 | 55 | 24/24 |

Au total, 2 144/2 297 valeurs numériques comparables diffèrent (tolérances absolue et relative 10⁻¹⁰), 261 disponibilités diffèrent, 93/96 nombres de diagnostics positifs diffèrent. T_log de F1 change dans 96/96 comparaisons, écart absolu maximal 17,0213 (taille classique 3). Un seul libellé F1 change : la classification de surface est moins sensible que la valeur descriptive et elle ne valide pas les régimes. Ancres C1/C2 : 96/96 valeurs changent, C3 : 38/38 comparables changent et 58 disponibilités changent, C4 : aucune paire conjointement qualifiée par présence numérique de d_null spectral, 61 disponibilités changent. Présence numérique ≠ passage de la porte F2. Les catégories spectrales textuelles ne sont pas comptées parmi les champs numériques.

Les huit F2 descriptives (B=3, sans stress, n=128) : 7 sans plateau, 1 indéterminée. Aucune inférence valide sur celles-ci, distinction stricte entre manque de plateau, qualification, et résultat négatif. F3 causal ne s'applique pas à l'ordre artificiel.

Les axes externes exacts représentent 25 niveaux de température ou champ par taille ; 5 flux (paramètre, |M|, ZZ, M², M⁴) en toutes les 20 orientations deux à deux, 80 scans avec 19 nuls lisses. 58 verdicts NON, 22 FRAGILE ; 9 p non ajustés égaux à .05, aucun verdict robuste. Le budget faible n'autorise aucune conclusion inférentielle sur la nouveauté des structures, et ces courbes déterministes physiques ne sont pas indépendantes entre niveaux. Il s'agit d'un contrôle descriptif, sans nouvelle phase. Les tailles finies ne comportent pas une singularité thermodynamique.

## Interprétation
Le tri modifie les dépendances temporelles apparentes, sans modifier les mesures conjointes ni les états physiques. Il constitue une falsification contrôlée de l'hypothèse que des signatures calculées sur des tirs non temporels seraient invariantes à leur ordonnance. Il ne réfute pas l'utilité de la dynamique temporelle sur des mesures réellement ordonnées. Il ne s'agit pas d'un défaut si l'estimateur est scientifiquement défini comme dépendant de l'ordre ; c'est le contrat d'utilisation qui doit identifier la sémantique de l'index. Ne pas traiter une série de tirs IID triés par amplitude comme une trajectoire physique.

## Reproductibilité
Le protocole a été fixé avant le premier calcul. D2 sur observations discrètes a généré de nombreux avertissements de conditionnement de régression (RankWarning natif, conservés dans les logs). Une optimisation algébrique locale de la recherche de fenêtre stable (sans modification du fichier de référence) a été qualifiée avant relance : 36 tests de tableaux, 6 profils complets dont F2 aux deux ordres (exact_adapter.py, adapter_parity.json). Premier calcul natif interrompu avant écriture d'un résultat agrégé, puis les 192 profils prévus exécutés par adaptateur. Rejeu indépendant 48 jeux exacts et six profils natifs à paramètres identiques ; quatre orientations externes représentatives rejouées (hors durée d'exécution). Les logs de calcul préliminaire/interrompu sont conservés à titre de traçabilité.
Exécuter depuis le répertoire où se trouve le monolithe V2.5.4, en plaçant ce dossier sous S41/ising.
```
python S41/ising/exact_adapter.py --parity
python S41/ising/exact_adapter.py --run
python S41/ising/ising_order.py --replay
python S41/ising/verify_axes.py
```
Python 3.12 ; numpy/scipy, code des originaux inchangé. Les 192 résultats détaillés, y compris les huit F2, et les 80 résultats axe sont conservés.
