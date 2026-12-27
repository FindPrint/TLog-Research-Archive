# S73-C — Formes normales de Landau et conditions d'observation

## Conclusion
Un résultat positif est confirmé dans le banc construit : une mesure indépendante du gain instrumental, à budget de deux flux identique, lève pratiquement l'ambiguïté entre les deux signes d'un paramètre physique. La référence 4 fonctionne bien pour deux des quatre variantes dimensionnelles mais ne satisfait pas le critère conjoint. Ni nouvelle classe, ni seuil universel, ni modification du monolithe.

## Vérité physique indépendante
Avec x'=a x−b x^(2p+1), b>0, le seuil exact est a=0 pour p=1,2,3. Le seuil ne dépend pas de la dimension estimée. Au seuil le retour est algébrique et confiné; pour a>0, deux équilibres non nuls stables. L'exposant de l'amplitude d'équilibre est 1/(2p). Solution exacte (pas de solveur approché) et paramètres donnés dans le protocole. Une forme normale à potentiel sextique de premier ordre possède coexistence a=−3b²/16, différente des spinodales −b²/4 et 0; résultat analytique indépendant, non testé en dynamique numérique. Voir THEORY_FR.md. D spatial est non défini dans ce modèle zéro-dimension spatiale; x possède une coordonnée d'état, p est l'ordre de non-linéarité. On ne teste donc pas une dimension critique supérieure spatiale.

## Exécution et périmètre
- 24 groupes DEV, 48 nouveaux groupes HELD, 3 états appariés par groupe (a<0, a=0, a>0), 3 strates p.
- 576 + 1 152 batteries de 29 champs (50 112 objets, numériques ou catégoriels/nulls), toutes conservées; batterie F3 à 5 vues, native à la seule vue principale n128/durée8. La batterie sur y ambiguë est calculée une fois par groupe/vue car les observations sont identiques pour les trois états. Pas de moyenne inter-ancres, pas de nouvelle interprétation des 4 classes.
- n64,128,256 à durée8; n128 à durée4,8,16. Les contrastes ne contrôlent pas tous les paramètres simultanément; cadence = durée/(n−1). Tous les tests de multiplication/division après estimation sont arithmétiques et ne prétendent pas acquérir des données supplémentaires. Pas d'extrapolation aux séries à trous.
- Source V3.2.5 gelée SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. PROTOCOL et run.py gelés avant DEV. Modèle DEV gelé avant HELD, checkpoint privé confirmé par le parent. Graines nouvelles, exclusives entre splits; p1,p2,p3 présents dans les deux splits.
- **Écart documentaire conservé :** le paragraphe de protocole sur le seuil libre mentionne p1,p2 DEV, alors que les groupes DEV déclarés et le code gelé contiennent effectivement p1,p2,p3. Les seuils ont été appris sur les trois strates, puis gelés. Le test est hors échantillon par groupes indépendants, pas un transfert à un p inconnu. Aucune sélection rétroactive ni variante nouvelle sur HELD.

## Acquisition : comparaison préétablie
Le gain g(t)=x_crit(t)/x_a(t) transforme toutes les conditions physiques en une même mesure y(t)=x_crit(t), bruit log-normal commun au premier flux; deuxième flux bruité indépendamment (copie red ou mesure de log g). À égalité de 2×128 mesures pour red et complémentaire, les 96 décisions ±a ont donné :

| Observations | Erreurs HELD | BER |
|---|---:|---:|
| Deux copies de y | 48/96 | 0,5000 |
| y + calibrateur du gain | 1/96 | 0,01042 |
| Mesure directe x sans gain (contrôle positif, 128 points) | 2/96 | 0,02083 |

Gain apparié .48958, IC percentile par groupes [.46875,.50000] (4 000 tirages, graine figée), comparateur direct et complément satisfont BER<=.15. Les 48 paires binaires sont strictement indiscernables sous la mesure red (même hash des observations pour −/0/+); à priors équilibrés borne de risque .5 sans abstention. La quasi-perfection du calibrateur est attendue dans la construction, où le gain artificiel porte précisément l'information manquante. Ce n'est ni un gain revendiqué de TLog, ni une performance clinique ou instrumentale mesurée. Le contrôle direct utilise moins de mesures qu'un couple de flux et ne fait pas partie de la comparaison à budget égal.

Pour a=0, aucun cas n'est exclu (48/48 estimés dans chacune des trois méthodes). Erreur absolue moyenne sur a: red .0226883, complémentaire .0199521, direct .0213273. Aucun verdict à partir du voisinage de zéro n'est ajouté après coup.

## Référence empirique, seulement dimensions locales
Seuils r=2,4,8 et seuil libre appris au DEV, orientation binaire choisie au DEV séparément pour chaque méthode et seuil, même groupe HELD. L'orientation n'est pas le signe théorique imposé. Tous les 96 cas binaires et les 48 critiques sont estimables pour ces quatre variantes à la vue principale.

| Voie/méthode | r2 erreurs /96 | r4 | r8 | Libre | a=0 : abs(d−4)≤.25 /48 | Critère r4 |
|---|---:|---:|---:|---:|---:|---|
| Native TwoNN |50|5|46|6|4|PASS|
| Native Levina–Bickel |0|0|48|0|9|FAIL (r2 aussi bon)|
| F3 TwoNN |48|48|48|28|0|FAIL|
| F3 Levina–Bickel |48|1|48|0|7|PASS|

Règle conjointe : 2/4 méthodes satisfont les seuils opératoires, pas 4/4. D'une part la valeur4 peut être utile sur un témoin local, d'autre part elle n'est pas spécifique, et elle ne définit pas correctement le régime au seuil physique lui-même. Aucun changement d'orientation après HELD. Comparaison native/F3 en méthodes séparées; leurs embeddings, supports et conventions ne sont pas interchangeables.

Descriptif secondaire sans seuil d'adoption : même trajectoire latente mais nouvelles conditions d'échantillonnage/bruit, signe d−4 de F3 LB change sur 62/144 lorsque n128→64 à durée8; 12/144 pour 128→256. À n128, duration8→4 donne 23/144, →16 donne 9/144. F3 TwoNN : 14/144,3/144,9/144,5/144 respectivement. Cela indique une dépendance de la signature au protocole d'observation, et pas une pure causalité de n isolée: les réalisations du bruit changent selon (n,durée) dans le générateur. L'arithmétique à d fixe est distincte : T=(d−r)ln n; changer n par facteur 2 ne retourne pas son signe si n>1, contrairement au ré-estimé d.

## Audit
audit.py ré-extrait les identités du tableau, 32 scores de référence (DEV+HELD), 216 labels d'acquisition et 1 728 batteries avec 29 champs, vérifie les groupes, empreintes d'alias, 145 152 identités scalaires et 56 identités rationnelles pour les potentiels. Les résultats descriptifs sont calculés séparément et n'affectent pas les portes préétablies. Pas de changement du monolithe ni d'utilisation de données humaines. Rejeu complet disponible via replay.sh. Sources et données entièrement synthétiques; réexécution requiert la source V3.2.5 publique exactement scellée, Python, NumPy, SciPy, et les dépendances de cette source. Environment Python3.12.16, NumPy2.3.5, SciPy1.17.0, Linux x86_64; calcul à un fil BLAS.

Rejeu intégral DEV puis HELD terminé : 9/9 fichiers de calcul exactement identiques octet par octet, puis audit numérique relancé avec succès (REPLAY.log).
