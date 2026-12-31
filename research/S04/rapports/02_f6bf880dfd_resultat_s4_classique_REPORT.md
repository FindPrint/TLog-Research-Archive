# F25-S4 — transfert spatial indépendant de R1 (CX gelé)

Critère primaire **non franchi** sur 72 chaînes indépendantes retenues, L96/144, trois T et deux algorithmes. 80 configurations S3 (rep<4 par strate) uniquement pour les ajustements ridge λ=1 sans clip; paramètres sérialisés avant score held. Observation égale 25% des spins, profils moyennes par ligne et par colonne en ordre spatial physique (jamais pseudo-temps aplati), n40/56→48/72. Vérité = fraction domaine géométrique maximal sur réseau complet, étendue 0,345–0,943.

| Comparateur | RMSE held |
|---|---:|
| Géométrie simple | .081245 |
| Base géométrie riche + profils simples + n + disponibilité | .049042 |
| Base + quatre ancres CX | .053151 |
| Base + C4 complet seul | .054439 |
| Base + quatre ancres + C4 complet (primaire) | .055625 |
| Base + quatre ancres + C4 complet + R1 | .055438 |
| Base + raw CX dédoublonné | .054728 |
| Base + raw numérique natif (2 champs additionnels) | .056662 |

Gain relatif R1 0,3354%, bootstrap apparié stratifié 95% [-0,0294%; +0,7878%]. ΔMSE −2,072e−5 [−4,708e−5; +1,884e−6]. Seuil ≥5% et borne haute négative échouent; base physique seule est préférable sur ce banc. Pas d'abstention ni différence de budget.

304 batteries natives de 29 champs, zéro exception. Les champs manquants restent tracés et imputés par médiane CX *seulement* pour projection verrouillée; indicateurs communs et exclusion train-only des constantes/duplicats affine exacts. Profils 0/160 train et70/144 held entièrement disponibles sur clés CX retenues; multidimension/fractal DeltaAlpha et Fmax jamais disponibles train, 50% held (changements n, transfert hors domaine). LocalPCA disponibilité affine à n train et non identique held; le modèle ne peut apprendre une disponibilité absente/constante. Taux clip ±10 ≈1,06% train/held. Aucune interpolation artificielle, aucun n substitué au nombre de points.

Audit: énergie 152/152, vérité et géométrie S3 replay80/80. Quatre replays indépendants de chaînes held à SHA identiques et records profil natif complets identiques. Rotation et décalage cyclique des mêmes spins observés (co-rotation du masque) modifient R1 jusqu'à 1,202 et 0,440 sur deux fixtures, sans changement de disponibilité; cette coordonnée n'est pas invariante à l'origine/axe dans ce test. Aucun réajustement post hoc. La réduction de RMSE géométrique S3 n'établit pas une contribution incrémentale de R1. Cette expérience ne réfute pas toute utilisation de R1, mais ne soutient pas son adoption comme observable universel ou physique de phase.
Commande v25s4_classique_run(output_dir,frozen_mono,cx_lock,s3_result,s3_raw_zip); entrées exactes vérifiées dans manifest. Le runner génère un dossier explicite, nécessite C++17, NumPy/SciPy. Références et paramètres du lock conservés sans modification.
