# S45 : qualification de deux profils numériques exacts

Cette révision **de CI**, approuvée le 29 décembre 2026, ne modifie aucun monolithe, texte théorique, archive scientifique, seuil, graine ou sortie historique. La [PR S85 #42](https://github.com/FindPrint/TLog-Research-Archive/pull/42) a connu trois échecs du contrôle historique (le monolithe réussissait) ; le push S86 avait réussi les deux contrôles. S84-D a identifié et reproduit la dépendance au dispatch de NumPy et OpenBLAS ; S86 l'a reproduite par intervention contrôlée sur le **smoke entier**. Les artefacts des échecs S85 n'ont pas été obtenus : leur différence exacte reste non vérifiée.

## Deux références distinctes, jamais de comparaison à tolérance

L'archive historique S66 reste épinglée au commit `efae97b02e8db79891c33d49a8e00188cff0c6e1`. Les trois sorties analytiques précoces doivent correspondre, sur les deux profils, à leurs références historiques originales. Les trois sorties du nouveau calcul sont vérifiées séparément :

| Sortie | Historique (AVX512 qualifié) | Haswell/AVX2 qualifié (référence S84 indépendante) |
|---|---|---|
| helpers.json | a4c2d03a6f13a8ca0d10d2fe959cfeb3d42f6c01ccad6bf7d333de8bbb7c913a | 51ba2739684a0f16930e9c57861e60bd9dc8bf0883c88dc66a8c1ebbd7503104 |
| ranks.json | b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773 | b46d478dd5262e445f5bd4a75df8d712a1aee639fa2485523dfcefb3e2981773 |
| white_00.json | 1b9e769dd37b88efadfd44af74bdffb1bda6c72de0763fc16425e15fc36eaafc | 6a51ad85147d709296917be9cc6e23feceb45a9307958b9ec0776998d4d5d7d5 |

Les hash AVX2 proviennent de [S84-D](../../research/S84/D_portability/REPORT_S84_D_FR.md), avant cette révision. Les deux réserves ne constituent **pas** deux observations physiques indépendantes. Les deux rejeux locaux complets réussissent au niveau de leurs empreintes, contrôles logiciels et archivage; ils ne sont pas une garantie d'une architecture GitHub quelconque.

## Contrat du contrôle GitHub

1. Vérifier l'ensemble des manifestes, les pins historiques et les tests logiciels existants. Exécuter **la commande historique originale** `reproduce/reproduce.py smoke` sans modifier son code. Conserver sa véritable sortie et son code de retour.
2. Si les six sorties historiques sont exactes avec sortie zéro : `HISTORICAL_BYTE_EXACT`. Si le profil natif est effectivement Haswell/AVX2 (CPU features et deux pools OpenBLAS à un thread), l'**unique** échec connu `Synthetic bank differs: helpers.json`, code 1, trois premiers fichiers historiques exacts, helpers/ranks égaux à la référence S84, trajectoire non exécutée : `HISTORICAL_NOT_BYTE_EXACT_KNOWN_AVX2`. Il ne s'agit **pas** d'un succès historique. Tout autre échec natif bloque.
3. Exécuter ensuite un rejeu **complet distinct**, depuis les mêmes sources gelées, profil explicitement qualifié Haswell/AVX2, sans forcer une ISA non supportée. Tester le même programme de préparation, vérification des sources, les trois premiers fichiers, les tests natifs et les trois nouveaux fichiers. Exiger les six empreintes du profil exactes, y compris white_00. Le statut `DISTINCT_AVX2_BYTE_EXACT_NOT_HISTORICAL` reste distinct. Un profil non qualifié ou toute autre différence bloquent.
4. Le contrôle combiné est vert uniquement si la décision 1–2 est admissible **et** le profil distinct complet 3 est exact. Aucune tolérance et aucun retour historique forcé à zéro ; les scripts rapportent les deux états et l'artefact conserve les fichiers. Le contrôle logiciel moderne est inchangé. Le watchdog AVX2 n'est ni une validation physique ni une prétention à une portabilité universelle.

Les sorties locales, tests de refus et vérification de classification de l'intervention contrôlée sont dans ce dossier. La commande historique reste disponible et son ancien workflow est préservé à [l'identique](../../provenance/S85-branch/layout/.github/workflows/reproduce.yml). Le manifeste original est conservé [ici](../../provenance/S85-branch/layout/MANIFEST_PUBLICATION.sha256).

```bash
python -O reproduce/test_s45_ci.py
python reproduce/verify_s45_ci.py --history /archive/S66 --out /nouveau/dossier
```

Durant l'intégration, la réussite locale ne se substitue jamais aux contrôles GitHub de la PR et aucune fusion n'est permise sur un contrôle obligatoire rouge.
