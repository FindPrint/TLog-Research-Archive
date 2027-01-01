# S108-C — Spécificité des rôles C1–C8

**Verdict : les réponses individuelles sont très nettes mais ne sont pas spécifiques aux rôles théoriques.** Aucun classement linéaire des classes, aucune dimension moyenne et aucune validation physique de la référence 4 ne sont établis. V3.4.6 est inchangé.

## Méthode et vérités indépendantes

Protocole et générateur gelés, graines séparées DEV/HELD. Six mécanismes contrôlés, chacun 8 groupes DEV, 24 réservés HELD; durée 256, cadence synthétique déclarée. Chaque groupe a deux bras appariés et deux répétitions témoins indépendantes générées sous le premier bras. Aucun apprentissage, sélection ou réglage par les réponses observées. Les 192 groupes totalisent 768 demandes de batteries F3 (736 calculs distincts par réutilisation des bras C1 exactement identiques), 22 272 emplacements historiques demandés. Chaque batterie préserve les 29 entrées, unités, états et familles H8. L'atlas des signaux synthétiques complets et des résultats est joint; aucune donnée humaine.

- **C1** : le même préfixe fini peut être prolongé soit par la constante du dernier point (suite bornée), soit par cette constante plus le nombre de pas futurs (suite non bornée). Ces extensions explicitement définies mathématiquement ne sont pas observées dans les 256 points et donnent exactement la même entrée. Aucune propriété asymptotique ne s'identifie à partir de ce préfixe seul. Il ne s'agit pas d'une simulation d'un système physique sous-jacent.
- **C2** : signal lisse à deux fréquences contre permutation aléatoire exacte de ses valeurs. Même multiensemble des observations, ordre différent; rugosité temporelle et non géométrie marginale. Le mélange n'est pas un modèle de chaos déterministe.
- **C3** : observable scalaire d'une rotation sur cercle, puis somme normalisée de deux rotations incommensurables sur tore. Dimension intrinsèque du modèle latent 1 ou 2, sans garantie que l'observable, une projection, la conserve. Ce n'est pas un point critique thermodynamique.
- **C4** : AR(1) avec coefficients 0,2 et 0,92, innovations communes et burn-in 256; variance stationnaire théorique égale, temps de relaxation différent. Lag-1 auxiliaire mesuré séparément; ce n'est pas une transition de phase ni une preuve de ralentissement critique hors de ce modèle.
- **C5** : une fréquence ou trois fréquences rationnellement indépendantes. Le nombre de composantes est prescrit, pas un index de complexité universel. Les oscillateurs idéaux n'ont pas d'exposant de Lyapunov positif.
- **C6** : rotation rigide et doublement sur le cercle, projection cosinus, même support intrinsèque circulaire et même support marginal continu. Exposants idéaux 0 et ln(2); phases représentées avec 1024 bits, incrément de rotation approximé à 53 bits, horizon 256. L'implémentation finie ne constitue pas elle-même une orbite chaotique asymptotique.

Les différences signées sont comptées par groupe, par champ et par mécanisme, sans moyenne inter-ancres. Les prédictions directionnelles explicites se limitent à 5 champs de rugosité, au lag-1 et au témoin MaxLyapunov. P-values exactes de signes bilatérales conditionnelles sur les paires non ex aequo sous l'hypothèse de symétrie du signe, Holm famille de 186 comparaisons (6 × 31 incluant les deux observables auxiliaires et cases non-testables p=1). Les catégories sont rapportées séparément; leurs changements ne sont pas traités comme des différences numériques. C7 est un contrôle strict de l'échangeabilité des deux bras nuls indépendants, avec analyse et correction séparées. Une seule famille globale expérimentale de nulls ne suffit pas à estimer le niveau d'erreur global sur des études futures; ce n'est pas une validation de tout modèle nul du moteur.

## Réserve HELD

| Mécanisme | Réponses signées Holm ≤ 5 % (31 possibles) | Interprétation |
|---|---:|---|
| C1 confinement | 0 | 24/24 profils exactement identiques; limite d'identifiabilité |
| C2 rugosité | 25 | 7/7 champs historiques C2 réagissent, mais 18 autres réponses |
| C3 géométrie latente | 22 | 2/5 champs C3 réagissent; nombreux autres champs |
| C4 relaxation | 18 | lag-1 monte 24/24; nombreux autres champs |
| C5 composantes | 27 | les 6/6 champs C5 réagissent; 21 autres réponses |
| C6 dynamique | 24 | 8/11 champs C6 réagissent; 16 autres réponses |

116/186 réponses globales; 0/186 sous nuls appariés. Il ne faut pas transformer les réponses hors famille en faux positifs de détection physique : les mécanismes changent légitimement plusieurs propriétés observables et les champs partagent parfois une source algébrique. C'est précisément la difficulté de la spécificité. Les 5 directions annoncées de C2 sont 24/24 positives chacune; lag-1 sous C4 24/24 et MaxLyapunov sous C6 24/24 positifs. Mais MaxLyapunov est également positif 24/24 dans C2, C3 et C5 par rapport à leurs témoins; C2 n'est pas un chaos déterministe, et C3/C5 sont des rotations quasi-périodiques. Le témoin de croissance locale n'est donc pas un certificat de chaos. C3 et C5 montrent aussi que des composantes différentes peuvent changer la géométrie reconstruite. Les relations de direction de chaque champ sont dans HELD_R2_summary.json (y compris indisponibles et égalités).

## C8, observation

Le préflight refuse exactement les 29 valeurs dans les quatre cas constant, trou intérieur NaN, variation sous résolution déclarée et série trop courte. Sur le même nuage de lignes non ordonnées, la batterie historique continue de livrer le scalaire MaxLyapunov en unités par pas; sa qualification temporelle est toutefois NOT_QUALIFIED_UNORDERED_ROWS et son support REFUSED_UNORDERED, valeur qualifiée par temps absente. Il faut respecter la qualification et ne jamais consommer le scalaire historique comme une mesure temporelle. C1 est une limite plus fondamentale: aucun garde numérique ne peut créer une information d'avenir absente.

## Provenance, corrections et rejeu

Le premier générateur R0 conservé produisait une phase modulaire à 31 bits, dont le doublement modulo 2^31−1 a une période divisant 31. Défaut découvert par inspection du générateur avant consultation des résultats; DEV R0 a été exécuté et est conservé tel quel, pas HELD R0. R1 a prolongé l'état de phase à 1024 bits, sans modifier les autres mécanismes ni les hypothèses; sa conversion multiplicative a débordé et le processus HELD R1 a calculé partiellement des groupes (réserve non intacte au sens informatique), mais a échoué avant l'écriture des résultats et aucune statistique de réserve n'a été consultée. R2 corrige uniquement l'ordre des opérations int/int puis multiplication, préserve les identifiants de graines et tous les autres mécanismes. Aucun seuil, hypothèse ou test n'a été ajusté d'après DEV/HELD. Le jeu R2 C6 est numériquement différent de R0 par correction déclarée. Le résultat reste un banc contrôlé, pas une validation prospective certifiée externalisée.

Fichier du moteur externe à fournir par TLOG_V346 (empreinte exacte dans protocol.json). Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Reproduction:
```
sha256sum -c GEL.sha256
python study.py --split DEV --jobs 2 --suffix _R2
python study.py --split HELD --jobs 2 --suffix _R2
python audit.py
python study.py --split DEV --jobs 1 --suffix _replay
cmp DEV_R2.json.gz DEV_replay.json.gz
cmp DEV_R2_summary.json DEV_replay_summary.json
```
7 599 contrôles de l'audit incluant un calcul indépendant par coefficients binomiaux, le contrôle de Holm et les signaux; deux fichiers DEV rejoués à l'octet près avec deux configurations de parallélisation. Pas de rejeu complet HELD indépendant de la première exécution.

**Suite :** préserver les six rôles comme hypothèses multidimensionnelles, et surtout étudier leurs profils conditionnels, chevauchements et négations; réserver des témoins ayant même marginale, même géométrie et des mécanismes dynamiques différents. C7 et C8 ne sont pas des régimes physiques. Le gain de spécificité devra être démontré à travers de nouveaux mécanismes, et non déduit d'une même réponse signée.
