# S116-D — Retour à l'équilibre après photoblanchiment (FRAP), levures Snf1

## Résultat

Un nouveau jeu de données biologique réel et effectivement accessible permet enfin de tester les 29 estimateurs sur des trajectoires assez longues, sans concaténer les cellules. La cible est un état de récupération physique futur observé après photoblanchiment. **L'ajout des 29 ne fournit pas de gain conjoint sur les deux modèles réservés.** C6 présente un petit gain local, nullement une confirmation de classe universelle ou de criticité.

### Source

Braam S., Tripodi F., Österberg L., Persson S., Welkenhuysen N., Coccetti P., Cvijovic M. (2024), [*Exploring carbon source related localization and phosphorylation in the Snf1/Mig1 network using population and single cell-based approaches*](https://doi.org/10.15698/mic2024.05.822), *Microbial Cell* 11:143–154, [texte intégral PMC11097897](https://pmc.ncbi.nlm.nih.gov/articles/PMC11097897/), licence CC BY pour l'article. La section méthodes renvoie au [dépôt public de l'équipe](https://github.com/cvijoviclab/Snf1-localization) pour les mesures et leurs traitements. Son fichier explicitement documenté comme contenant les mesures et corrections, `Processed_data_FRAP/240304_FRAP_complete_dataset.csv`, est accessible publiquement et contient les intensités originales mesurées dans des colonnes distinctes. Taille 1 099 675 octets et [identifiant Git blob](https://api.github.com/repos/cvijoviclab/Snf1-localization/git/blobs/9c8ba5386889bda8dcc57f2b4a0228427ec6a178) vérifiés ; SHA256 exact dans le JSON. La licence GitHub propre au CSV n'est pas déclarée, donc le CSV ni les sorties individuelles ne sont redistribués. Le service Figshare ([DOI données brutes](https://doi.org/10.6084/m9.figshare.25397803)) renvoie HTTP 403 via son API ; le dépôt auteur indépendant publié dans l'article a fourni le fichier, sans contournement de ce refus.

### Qualification

- 7 000 mesures, 70 cellules ×100 acquisitions, trois occasions expérimentales, 5 acquisitions préflash et 95 postflash par cellule.
- Les ID sont uniques par image. La trajectoire est reconstruite uniquement d'après le triplet occasion, condition, cellule et l'ordre des acquisitions explicitement déclaré. Les 70 trajectoires passent les contrôles locaux de support, référence positive et continuité. Aucun point supprimé/concaténé/rééchantillonné en S116.
- Deux occasions pour apprendre (47 cellules), une occasion entièrement réservée (23). La véritable unité de validation de transfert est donc **une seule occasion**. Aucune p-valeur à 23 degrés indépendants, aucune démonstration de robustesse inter-laboratoire.
- La fluorescence nucléaire est corrigée par le fond et par l'intensité de cellules voisines simultanément observées, en utilisant exclusivement les préscans de la cellule pour fixer les deux niveaux initiaux. Le calcul ne réutilise pas la normalisation globale ajustée par les auteurs sur le corpus.
- 48 premières valeurs postflash pour le modèle (même budget), 15 dernières valeurs pour la cible médiane, séparées temporellement. Cadence médiane 0,43825 s ; dispersion maximale relative intratrajectoire 0,043 % ; cadence et agenda de mesure explicités aux comparateurs. 48 acquisitions ne signifient pas une durée identique pour toutes les cellules.
- La géométrie nucléaire est ici une aire relative mesurée pendant les préscans, pas une dimension intrinsèque mesurée ni une dimension spatiale variable. Le document de méthodes et le README du modèle divergent sur la concentration de la condition de faible glucose (0,05 % et 0,005 %). Cette condition reste donc une catégorie textuelle `glu005`, sans reconstruire une dose numérique.
- La relaxation est un phénomène physique réel, mais la cible et le prédicteur proviennent de moments d'un même événement FRAP. Ce n'est pas une mesure indépendante d'un coefficient de diffusion ou d'un seuil de bifurcation. Le ralentissement critique proprement dit exige une proximité de seuil et des réponses suffisamment petites, non établies dans ce corpus. Le temps de récupération et le mouvement d'un réseau de protéines ne sont pas assimilés à la criticité.
- Les trajectoires ont été présélectionnées par l'étude source sur la qualité des images ; le nombre total de cellules initialement enregistrées n'est pas observable dans ce CSV. Pas de connaissance des lots/plaques à l'intérieur d'une occasion.

## Comparaison réservée

Les MAE ci-dessous sont exprimées en unités d'intensité relative sans dimension. Une baisse est favorable. Les comparateurs simples incluent persistance sur les derniers points du préfixe, relaxation exponentielle ajustée sur le préfixe, puis modèles BASE exploitant les mesures classiques de niveau, pente, dispersion, autocorrélation et métrologie ainsi que le pronostic exponentiel. Le critère cible est une mesure postérieure, non un autocorrélogramme redéfini en cible.

| Modèle | Ridge | ExtraTrees |
|---|---:|---:|
| BASE | 0,064112 | 0,072638 |
| BASE + les 29 champs F3 | 0,072182 | 0,072506 |
| BASE + C2 | 0,066283 | 0,072704 |
| BASE + C3 | 0,064641 | 0,071139 |
| BASE + C5 | 0,065953 | 0,070772 |
| BASE + C6 | 0,063890 | 0,069925 |

- Persistance simple : 0,128226. Ajustement exponentiel direct : 0,081985.
- +29 : dégradation Ridge 12,59 %, amélioration ExtraTrees 0,18 % (négligeable ici). C6 donne −0,35 % et −3,73 % d'erreur, respectivement, mais aucune sélection confirmatoire n'est permise sur cette réserve unique.
- Chaque champ est également testé séparément avec BASE (29×2 comparaisons, toutes conservées dans le JSON). Par exemple DFA_Dim et Hurst donnent la même amélioration Ridge (0,001 environ de MAE), conformément à leur dépendance algébrique F3, pas deux confirmations indépendantes.
- Les trois analyses de famille, la quatrième C6, les 29 analyses individuelles et la combinaison intégrale ne sont pas des expériences indépendantes ; toutes utilisent la même réserve. Nous ne réajustons donc pas un choix sur ce résultat.

### Sémantique C1–C8

C1 : persistance/récupération. C4 : réponse exponentielle, dispersion et autocorrélation comme témoins descriptifs. C2, C3, C5, C6 : les 70 batteries F3 ont fourni 1 605 valeurs/2 030 requêtes, pas toutes estimables. MFA_Dim, MaxLyapunov, MultifractalDeltaAlpha et SingularityFmax : 0/70 ; SpectralDimension : 2/70, LocalPCA : 22/70, GraphDimension : 41/70. La qualification numérique n'est pas une certification physique. Aucune moyenne entre ancres ; chaque champ est transmis séparément et les masques restent distincts. Quatre champs sont exclus des modèles faute de disponibilité DEV, un de dispersion nulle ou sous résolution, et les transformations sont ajustées uniquement dans DEV. C7 : modèle exponentiel comparateur, nul statistique de criticité non qualifié. C8 : résolution, cadence, normalisation causale, groupes, ambiguïté de traitement et refus explicites. Pas de référence dimensionnelle 4 à tester.

Vitesses exponentielles des premiers points, médianes descriptives sur les trois conditions (s⁻¹) : glu005 0,05372 ; glu2 0,06255 ; gly2 0,08705. Ce sont des ajustements sur préfixe ; pas une indépendante mesure de transport, ni une estimation du taux physique du système qui serait certifiée.

## Autre source considérée

[EMBL-EBI S-BIAD2120](https://doi.org/10.6019/S-BIAD2120) (CC BY 4.0) fournit 121 fichiers FRAP pour Arabidopsis, mais le protocole annonce deux régimes de cadence différents : 30 images espacées de 265 ms puis 24 images espacées de 10 s. Fusionner ces blocs en un flux uniforme serait une erreur de métrologie ; chaque bloc est sous le minimum F3 de 40. Une analyse spécifique du retour reste possible sur données et géométrie qualifiées, mais n'a pas été exécutée ici. Autres sources FRAP à fichiers trop volumineux ou sans licence de données établie non consommées.

## Reproduction

Le protocole horodaté par empreinte a été figé avant l'analyse des intensités et cibles, après qualification de schéma et du support temporel. `run.py` est le script original S116 et prend deux fichiers externes : CSV auteur identifié ci-dessus et monolithe V3.5.0 figé (SHA256 complet dans le JSON). Il ne télécharge aucune donnée de sa propre initiative. Lancer :

```sh
python run.py --source 240304_FRAP_complete_dataset.csv --core TLog_V3_5_0_Universel_Candidate.py --output result_replay.json
cmp result.json result_replay.json
```

Deux exécutions indépendantes sont identiques octet pour octet pour le rapport JSON public et les sorties dérivées privées. Environnement de calcul Python 3.12.16, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0, fils BLAS limités à 1. Les résultats ne forcent aucune nouvelle fonctionnalité ni recalibration de TLog.
