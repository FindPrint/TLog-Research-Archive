# S124-D — Acquisition complémentaire à coût scalaire égal, orientation d'un corps rigide

**Statut : expérience réelle, 0/3 portes confirmatoires franchies.** Résultat local en faveur de la complémentarité à l'horizon long, avec refus de support importants. Ni universalité de TLog, ni adoption de méthode, ni référence dimensionnelle 4 démontrées. Monolithe V3.6.1 inchangé.

## Source et qualification avant calcul

Laidig, D., Caruso, M., Cereatti, A., Seel, T. (2021), *BROAD—A Benchmark for Robust Inertial Orientation Estimation*, Data 6(7), 72. [Article primaire](https://doi.org/10.3390/data6070072). [Dépôt institutionnel](https://doi.org/10.14279/depositonce-12033). Jeu CC BY 4.0 ; source des auteurs [GitHub](https://github.com/dlaidig/broad), commit figé `7e2f8189bb4a3ac91eae32c69b6bc87f08a6e2ad`. Les fichiers tiers ne sont pas redistribués ici, malgré la licence permissive. Le manifeste des tailles et objets Git est dans `source_metadata.json`.

Le système comporte un capteur inertiel (gyroscope rad/s, accéléromètre m/s², magnétomètre µT) et une mesure optique par un réseau de huit caméras à 120 Hz suivant un support rigide. La pose a été rééchantillonnée au temps de l'IMU (2000/7 Hz). La mesure optique est physiquement distincte de l'IMU, contrairement aux deux repères optiques de S123-D. **Elle n'est pas statistiquement indépendante au sens absolu** : les auteurs ont ajusté la synchronisation par comparaison des vitesses angulaires et l'alignement des repères sur des enregistrements dédiés. On utilise les alignements publiés, sans réajustement. Le magnétomètre n'est pas utilisé ici. Il ne s'agit ni d'un diagnostic médical, ni d'un essai d'un véhicule, ni d'un cohortage externe.

39 acquisitions, 2 422 423 instants, chacune distincte en tant qu'enregistrement ; appareil/site communs. Essais de rotation, translation, combinaisons, tapotements, vibration, aimants et environnement de bureau. Cette source ne doit pas être interprétée comme 39 dispositifs indépendants.

## Protocole

Le protocole JSON et son empreinte ont été écrits avant téléchargement des signaux. Les essais impairs sont DEV (20), pairs HELD (19). Aucun gain, seuil ou hyperparamètre n'a été ajusté sur DEV ou HELD ; gain de correction fixé a priori (constante de temps 2 s), contrôle de norme fixé à ±10 % de g. Les traitements de DEV puis HELD ont été exécutés et sauvegardés séparément, puis ensemble, avec identité exacte. C'est un gel opérationnel interne, pas un préenregistrement public horodaté.

Pour chaque horizon de 280, 1120 ou 4480 pas (~0,98, 3,92 et 15,68 s), former des intervalles non chevauchants à partir de zéro au sein de chaque acquisition. On exige au moins 80 % de pas étiquetés en mouvement par le jeu source, données finies sans imputation, quaternions à norme 1 ± 10⁻⁴, accéléromètre non nul, au moins deux intervalles par acquisition/horizon. Les poses optiques ne servent qu'à l'initialisation commune, à l'évaluation angulaire finale et au diagnostic descriptif indépendant de la prédiction. L'initialisation représente une mesure disponible imposée à tous les comparateurs ; ceci **n'est pas** une estimation absolue autonome de l'orientation.

On propage la direction du haut e_z dans le repère local du capteur via la rotation de signe opposé à la vitesse angulaire. Comparateurs :

- **Gyro dense** : un triplet gyroscopique par pas H, coût 3H scalaires.
- Gyro demi-cadencé : un triplet gyroscopique pour deux pas, coût 1,5H.
- Accéléromètre direct : dernière direction du vecteur d'accélération, sur l'essai à budget dense 3H (le calcul seul pourrait coûter moins). Comparateur de direction, pas estimateur de pose complète.
- **Fusion** : un triplet gyroscopique pair et un triplet accélérométrique impair par deux pas, coût 3H. Propagation sur deux pas, suivie d'une interpolation convexe renormalisée vers la mesure d'accélération.
- **Fusion gardée** : même coût et gain, mise à jour complémentaire seulement si la norme du triplet accélérométrique reste à ±10 % de g ; si refus, le coût échantillonné demeure comptabilisé. Il s'agit d'une condition de signal, pas d'une garantie de validité physique.

Budget égal en nombre de scalaires acquis (840, 3360, 13 440) ; aucune équivalence de prix, énergie, bande passante ou fiabilité matérielle n'est affirmée. L'initialisation optique commune et le système d'évaluation ne sont comptés dans aucun modèle. Même IMU pour les deux canaux inertiels : capteurs distincts par fonction, mais appareil commun.

L'erreur est angulaire (degrés), RMSE par acquisition sur les fins de fenêtres, puis moyenne des RMSE des acquisitions (une acquisition = une contribution). Porte primaire pour chaque horizon HELD : 19/19 acquisitions qualifiées, réduction d'au moins 10 % contre gyro dense et contre accéléromètre direct, et victoire sur gyro dense pour plus de la moitié des acquisitions. Pas de test inferentiel sur pseudo-réplications ni d'adaptation en cours d'évaluation.

## Résultats réservés

| Horizon | Acq. qualifiées | Fenêtres | Gyro dense | Gyro demi | Acc direct | Fusion | Fusion gardée | Victoires gardées |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0,98 s | 19/19 | 2492 | 1,480° | 1,890° | 24,435° | 2,390° | 1,942° | 0/19 |
| 3,92 s | 19/19 | 581 | 1,764° | 2,105° | 24,195° | 2,809° | 2,136° | 4/19 |
| 15,68 s | 16/19 | 109 | 3,513° | 3,734° | 24,003° | 3,166° | 2,811° | 10/16 |

114/117 cellules acquisition × horizon qualifiées sur DEV et HELD, 6 591 fenêtres qualifiées. Au dernier horizon, essais 8, 14, 28 refusés chacun (un seul intervalle admissible) à cause de phases insuffisamment longues de mouvement et/ou valeurs non finies. **Aucun remplacement ou abaissement de seuil.**

Les trois portes restent en échec. La fusion gardée augmente l'erreur de 31,25 % et de 21,11 % aux deux premiers horizons. Au troisième elle réduit l'erreur de 19,98 % sur les 16 acquisitions admissibles, mais ne respecte pas la porte de support complet. Le même effet qualitatif aux horizons courts est visible en DEV. Les scores par types de mouvement sont conservés dans les agrégats JSON ; ils sont descriptifs, souvent fondés sur un ou deux essais de même type, sans correction de multiplicité ni nouvelle sélection.

## Pourquoi ? Diagnostic exploratoire réservé (aucune nouvelle porte)

Un accéléromètre n'est pas un inclinometètre pur en mouvement : il mesure la force spécifique, composée d'une contribution gravitationnelle et de l'accélération de translation. Même un vecteur de mesure exactement de norme g peut avoir n'importe quelle orientation. Par exemple, g(sinθ,0,cosθ) a toujours norme g, mais un angle θ avec la verticale ; une porte fondée uniquement sur la norme ne suffit donc pas à isoler la gravité.

Dans les intervalles réservés, la correction est acceptée en moyenne sur 46,4 %, 46,2 %, 46,7 % des pas candidats selon l'horizon. Pourtant, l'écart angulaire moyen entre direction instantanée de l'accéléromètre et verticale optique vaut environ 17,0°, 17,2°, 16,8° sur l'ensemble des pas des fenêtres. Même parmi les fenêtres où la majorité des corrections passe la garde de norme, 97/1083, 19/258, 2/51 ont un écart moyen de direction accélérométrique >10° (écart sur la fenêtre entière, pas seulement les pas acceptés). Ce diagnostic ne prouve pas un mécanisme d'erreur unique ; il illustre la qualification insuffisante de la seule norme.

À l'horizon court, l'intégration dense de vitesse angulaire possède une faible erreur, et remplacer la moitié des échantillons par une mesure potentiellement contaminée dégrade la précision. Aux horizons longs, l'erreur de gyro s'accumule ; la correction peut devenir utile lorsque sa contribution est moins dommageable. La moindre précision du gyro demi-cadencé montre aussi que seule la quantité d'information ne suffit pas : la nature et la cadence des observations comptent. Le gain de fusion à long horizon n'est pas un résultat confirmatoire, et porte sur des fenêtres admissibles potentiellement sélectionnées par le support.

## Conséquence pour l'instrument TLog

- C8 : observabilité. Distinguer orientation relative, verticale gravitationnelle, et translation ; une mesure de norme ne distingue pas les trois.
- C9 candidat : qualification des repères, synchronisation, résolution, bande passante et support ; ne pas transformer refus en zéros ni en verdicts.
- C10 candidat : acquisition complémentaire conditionnelle à la durée, à la perturbation et au coût déclaré. L'acquisition complémentaire n'est pas automatiquement plus informative.
- Pas de dimension 4 connue, ni de cible dimensionnelle dans cette expérience. Les 29 estimateurs ne sont pas utilisés ici : la tâche est une inférence d'orientation avec comparateurs physiques directs et un repère optique. Leur introduction sans hypothèse spécifique de valeur serait un changement de question ; le banc n'évalue donc pas leur performance.
- Aucune modification du moteur ni transposition causale/physique universelle.

## Rejeu

Python 3, NumPy, SciPy. Télécharger les 39 fichiers MAT originaux depuis le commit de `source_metadata.json` dans un dossier DATA (le script `fetch_source.py` vérifie les tailles et empreintes Git), puis :

```sh
python study.py --selftest
OPENBLAS_NUM_THREADS=1 python study.py --data DATA --split DEV --output dev.json
OPENBLAS_NUM_THREADS=1 python study.py --data DATA --split HELD --output held.json
OPENBLAS_NUM_THREADS=1 python study.py --data DATA --split ALL --output all.json
OPENBLAS_NUM_THREADS=1 python audit.py --data DATA --all all.json --dev dev.json --held held.json --output results.json
```

9 054 assertions indépendantes (intégrité des fichiers, splits, budgets, RMSE, refus, formule quaternionique du comparateur accélération directe, agrégats et portes). Les agrégats publics ne contiennent ni pose ni signal brut ; la sauvegarde privée intègre les sorties dérivées détaillées. Les exactitudes de rejeu sont obtenues dans un même environnement logiciel, pas une promesse de portabilité bit à bit.
