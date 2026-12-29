# S84-D — Reproductibilité numérique historique S45 et audit technique V3.3.0

**Périmètre :** calcul logiciel, portabilité conditionnelle et témoins synthétiques. Aucun essai physique, aucun nouveau seuil de TLog, aucune modification de la candidate V3.3.0, aucun remplacement du contrôle historique. Les résultats de ce volet ne sont ni une validation de la référence 4 ni une validation C1–C8.

## 1. Incident historique : deux échecs authentiques, même résultat

Le [commit S83](https://github.com/FindPrint/TLog-Research-Archive/commit/49e97abbc461cd795a5aab1a02d0a3e814739c07) a réussi le contrôle principal **52379328592** (job verify 162015503296, 28 décembre), dont les trois fichiers nouvellement calculés. Le [contrôle sur le tag 52522768007](https://github.com/FindPrint/TLog-Research-Archive/actions/runs/52522768007) a ensuite échoué à deux reprises (jobs verify 162496106581 et 162498306015), dans la première comparaison des banques synthétiques, **helpers.json**. Dans le journal de la seconde tentative, les trois rejeux analytiques/préalables passent exactement. Le script historique s'arrête au premier fichier différent : **white_00.json n'a pas été produit sur les deux runners en échec**.

Les deux artifacts authentiques ont été téléchargés par le connecteur GitHub et vérifiés :

| Artifact public du workflow | Taille octets | SHA-256 du ZIP original |
|---|---:|---|
| 18144634956, tentative 1 | 34 763 | 8e009003b91c02011aea5bb701b27aba5d1b9b594a57704cd1de8dfd59e7e374 |
| 18145836649, tentative 2 | 34 763 | 2a9c801618f68530e0aaafb0624da55c6ab16bb7a0a707da6ad766caa3c26221 |

Le contenu synthétique **helpers.json** et **ranks.json** est identique à l'octet près entre tentatives 1 et 2. Les deux environnements rapportent AMD EPYC 7763, NumPy 2.3.5, SciPy 1.17.0, Python 3.12.16 (GCC 13.3.0), OpenBLAS 0.3.30 dispatch Haswell, un thread, AVX2/FMA3, pas d'AVX512. L'absence de fichier CPU sur le run principal réussi n'autorise pas à identifier son processeur : le workflow est explicitement configuré pour publier le diagnostic uniquement en cas d'échec. Les hashes et le succès de ce run sont confirmés dans le journal original.

Les dossiers `portability/ci/attempt1` et `attempt2` conservent les JSON synthétiques **exacts**, les seules métadonnées numériques sélectionnées et les empreintes des fichiers originaux ; les extraits de log sont limités aux étapes utiles (suppression des codes ANSI). Les ZIP bruts, logs complets, hostnames et chemins locaux des runners ne sont pas redistribués. Le fichier `SOURCE_PROVENANCE.json` fixe les identifiants et empreintes. Il ne contient aucun jeton ni URL temporaire.

## 2. Expérience d'intervention factorielle sur le dispatch numérique

La source primaire historique est le [commit S66 conservé](https://github.com/FindPrint/TLog-Research-Archive/tree/efae97b02e8db79891c33d49a8e00188cff0c6e1). L'archive `Campagne_S45_Blackbox_public.zip` (111 entrées, 110 empreintes internes conformes) et les deux sources Blackbox ont été téléchargées aux chemins épinglés. Leurs trois SHA d'origine sont conformes au manifeste historique. Le banc `bench_s45.py` de cette archive a été exécuté sans modification. Les trois sorties testées correspondent exactement à la fin de `reproduce.py smoke`: fast --workers 1 et run_one((0,0)). Cette intervention locale ne revendique pas un rejeu intégral de tous les ZIP publics historiques.

Sur **un même** hôte AMD EPYC 9V74, Linux x86-64, Python 3.12.16 Clang, versions NumPy/SciPy/OpenBLAS identiques aux versions du runner, le dispatch natif est **SkylakeX + AVX512**. À nombre de threads, source, graines et environnement logiciel constants, deux facteurs du dispatch sont manipulés **séparément**, puis ensemble :

- BLAS : dispatch natif SkylakeX versus choix Haswell (proc. disposant effectivement d'AVX2/FMA3/F16C).
- NumPy : extensions activées nativement versus désactivation des six indicateurs AVX512 présents (F, CD, SKX, CLX, CNL, ICL). Aucune instruction absente du CPU n'est forcée.

| Dispatch BLAS / NumPy | helpers.json SHA préfixe | Feuilles numériques différentes | ranks.json exact | white_00 différent / max abs |
|---|---|---:|---|---:|
| SkylakeX / AVX512 natif | a4c2d03a6f13 | 0 | oui | 0 / 0 |
| Haswell / AVX512 | 85d65f3e8e69 | 686 | oui | 636 / 1,42e−14 |
| SkylakeX / AVX2 | d23793b0d1fd | 10 | oui | 76 / 6,22e−15 |
| Haswell / AVX2 | 51ba2739684a | 686 | oui | 656 / 1,42e−14 |

**Résultat fort mais limité :** le profil natif produit les trois SHA historiques **identiques à l'octet près** ; le profil Haswell+AVX2 reproduit les deux SHA publiés des runners en échec **exactement**. Les deux facteurs contribuent aux différences numériques : Haswell seulement et AVX2 seulement ne produisent pas le même SHA de helpers que le runner. Le fait que les profils fournissent des sorties différentes sur *le même processeur* exclut une simple variation aléatoire de la graine comme explication du cas étudié. Il établit une cause suffisante pour reproduire le symptôme ; il ne prouve pas qu'aucun autre facteur ne puisse intervenir sur d'autres plateformes, ni l'identité du CPU du run principal.

La différence se concentre dans les valeurs continues de trois aides : BoxCounting (120 feuilles, max 2,22e−16), HurstRS (132 feuilles, max 2,22e−16), MFDFA (434 feuilles, max 1,1413e−13, dans l'ancienne version aux gains 10^120). La MFDFA de la candidate historique présente au plus 3,55e−15 sur les valeurs d'exécution et 2,22e−15 sur la valeur de base. Les 384 lignes de helpers, les 36 refus invalides, les 16 cas de parité et **tous les rangs** gardent leur structure et tous leurs drapeaux. Dans le témoin local white_00, les 656 changements du profil Haswell+AVX2 concernent les quantités continues, dont max global 1,421e−14 sur n_eff ; aucun changement de rang/p-valeur, décision ou qualification. Ce dernier constat est un résultat **local** : white_00 est absent des artifacts des jobs échoués, donc on ne lui attribue pas une comparaison inter-runner.

Le helper `replay_profile.py` a été introduit à part, avec vérification des trois sources et trois empreintes originales, contrôle CPU+dispatch réel, threads fixés dans le processus enfant seulement, et **sortie non nulle si le moindre SHA diffère**. Deux rejeux supplémentaires par ce helper : profil natif 3/3 et exit 0 ; profil match-ci exit 1 (helpers et white_00 différents), même empreinte que chacun des runs contrôlés. Aucun changement au code historique ou aux critères de CI.

## 3. Diagnostic numérique typé : complément, jamais un PASS S45

`compare_s45.py` sépare deux objets :

1. **strict_byte_exact** : comparaison des octets. Seul l'ensemble strict des trois fichiers correspond à une réussite de ce sous-banc historique. Le helper vérifie la référence SHA préalable. La comparaison stricte reste la valeur de sortie par défaut.
2. **diagnostic_numeric_qualified** : diagnostic post hoc limité à certains chemins explicitement continus de ce schéma historique. Les nombres entiers, booléens, chaînes, identités, longueurs, nulls, clés, paramètres de gain, décisions, p-valeurs et rangs ne bénéficient d'aucune tolérance. Les changements de signe, passage exact par zéro et bascule autour de 4 sont refusés même s'ils sont extrêmement petits. La borne de diagnostic est 10^-12 max(1, |a|, |b|), uniquement pour les champs reconnus, conservatrice par rapport au critère de proximité original du banc (10^-6). Cet outil n'est ni une certification d'erreur d'estimation ni une justification de changer le protocole historique.

Les 16 adversaires documentés sont réussis : changement de p-valeur de 10^-14, drapeau, support absent, gain, type, masque, décision, bascule autour de 4 ou zéro, erreur matérielle refusés ; très faible perturbation d'un champ continu admissible. Un bank partiel reste non qualifié dans son ensemble. Les deux artifacts CI ont 686 différences continues sous la borne, **mais résultat strict échoué et diagnostic global incomplet** (white_00 absent). Les quatre banques locales (trois fichiers chacun) ne changent aucune décision observée, mais trois ne sont pas exactes. Ne jamais transformer ce résultat en généralité scientifique ou en succès historique.

### Rejeu

Dans l'archive S84-D extraite, le dossier `portability/frozen/` contient *uniquement* le banc historique et ses deux sources scellées nécessaires, pas une copie de tout le dépôt, pas un nouvel instrument. Les trois références scellées sont dans `portability/reference/`. Les sources historiques intégrales restent à leur lien épinglé.

```sh
# Sous-environnement dédié : CPython 3.12, lock d'origine Linux x86-64;
# tester NumPy 2.3.5, SciPy 1.17.0, threadpoolctl 3.6.0.
python portability/replay_profile.py --profile native --out new_native
python portability/replay_profile.py --profile match-ci --out new_matchci
# Exit 1 est attendu si le résultat strict diffère. Ne pas ignorer.
python portability/test_comparator.py portability/reference
python portability/compare_s45.py --reference portability/reference --replayed new_matchci --out diag.json --mode diagnostic
```

La variante `--profile coreonly` et la variante `--profile simdonly` contrôlent les deux facteurs séparément. Aucune contrainte n'est imposée à un autre script ou aux futurs calculs scientifiques. Les différents profils ne constituent pas de nouvelles réserves statistiques.

## 4. Audit nouveau du monolithe V3.3.0, intact

SHA-256 : `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`. Le `--verify` réel confirme théorie, sections, registre et extensions statiques. L'audit indépendant compte **154/154 assertions, 31 invocations CLI**. Le second rejeu de l'audit produit exactement le même JSON (SHA-256 ec2569be72085f80d0cb0503f9a583bb415d31a309f938282b2a300b7b77f6fc). Les cas sont engendrés dans le script, aucune donnée externe.

- Ordonnée exacte (époque 10^19) : origine décimale et coordonnées relatives préservées. 22 prédictions affines examinées contre une régression rationnelle indépendante sur petits entiers ; chaque support est strictement passé.
- Suffixe très différent : les sept tableaux causaux testés préexistants restent identiques. Changer uniquement l'observation courante ne change pas la tendance à cet index. Le mode rétrospectif change quand le suffixe change et il est explicitement déclaré non prédictif.
- Lacune, saut d'horloge, duplication d'axe : refus et réinitialisation au bon support. La batterie ne fusionne pas de segments distincts.
- JSON strict, paramètre inconnu, axe non déclaré, doublons de clés, entier non représentable, sortie alias de l'entrée, sortie existante : refus corrects. L'écriture dans un nouveau fichier et la sortie stdout sont égales ; le fichier d'entrée reste intact dans toutes les invocations.
- Flot scalaire synthétique indépendant, paramètre d_c vrai **3,55** (pas 4), c=0,69, a=0,28. Ajustement retrouvé à l'arrondi près ; le D_dyn cible vaut 3,1999999765 pour la vérité stipulée 3,2, alors que le d_geometry déclaré vaut 3,8. Modifier d_geometry à 9,1 ne change ni le fit ni le D_dyn. Modifier HOLDOUT n'altère pas le fit, mais refuse la cible. Une valeur initiale de couplage hors support, trop peu de niveaux externes, une identité/courbe dupliquée, un axe non physique déclaré ou des données résiduelles sont refusés.
- Tables de routes/tests statiques et définitions principales uniques. Le code source reste exactement à la SHA d'origine. Pas de prétention de validation d'une dimension physique.

La première tentative du **script d'audit**, et non du monolithe, a choisi par erreur le même chemin pour son propre fichier d'entrée et sa sortie dite nouvelle. Le monolithe l'a refusé correctement. Le script a été rectifié et les listes de valeurs/axes des fixtures sont copiées pour empêcher leur mutation entre essais. Cette correction de fixture est conservée (`audit_v33_cli_R0_fixture.py`, extrait d'erreur expurgé). Les critères contractuels n'ont pas été changés.

### Nouveau témoin C7/C8 : masque externe identique ≠ passé d'ajustement identique

Aucun bug d'inférence automatique démontré, car le contrat annonce précisément **SAME_TRANSFORM_AND_NONEMPTY_EXTERNAL_SUPPORT_ONLY**, n'annonce aucune p-valeur et fournit les indices de fit. Mais le témoin suivant est utile au futur protocole scientifique.

Série observée `[0,.2,.4,3,4,8,9,10,11]`, nul identique avec premier point manquant, résolution déclarée 1, min_support 3, fenêtre 8. Pour les deux, le masque externe de résidu vaut [0,0,0,0,1,1,1,1,1]. Pourtant, à l'indice 4, l'ajustement de l'observé utilise [0,4) (quatre points) et le nul [1,4) (trois points). Ces histoires distinctes persistent jusqu'à la fin. L'observé refuse la faible étendue initiale et le nul redémarre après la lacune. Une sélection par seul masque du résidu égale pourrait confondre deux opérateurs effectifs.

**Recommandation :** avant une calibration C7, contrôler conjointement les indices de sortie, les supports d'ajustement `fit_source_indices_half_open`, les cadences, les résolutions, les règles de reset et les supports internes de chacun des 29 estimateurs ; qualifier les cas contraires plutôt que combler les lacunes. L'instrument a déjà donné toutes les informations nécessaires. Il n'est donc pas nécessaire de lui ajouter une couche ou de modifier son code à ce stade.

```sh
python /chemin/TLog_V3_3_0_Universel_Candidate.py --verify
python cli/audit_v33_cli.py --monolith /chemin/TLog_V3_3_0_Universel_Candidate.py --out new_cli
```

## 5. Décision de maintenance

- **Conserver S45 strict inchangé et visible.** Les deux échecs du tag sont explicables par reproduction expérimentale ; ils ne sont pas reclassés en succès. Les sorties et SHA historiques sont conservés. Le succès du run principal reste valide.
- Pour un futur runner exact, sélectionner **uniquement un hôte dont les capacités sont effectivement observées** : noyau numérique, ISA supportée, version/compiler/wheel lock, dispatch runtime, threads. La combinaison observée SkylakeX+AVX512 constitue un exemple reproduit, pas une preuve universelle ni une raison de forcer AVX512 sur Haswell ou un CPU ne l'exposant pas. Retenir l'empreinte et le profil réels même en cas d'échec. Une qualification d'environnement ne dispense jamais de la comparaison des SHA.
- Option de CI séparée détaillée dans `PROPOSITION_CI.md`, sans remplacement de l'étape existante, pas de tolérance globale, et diagnostic des cas hors qualification.
- Aucun besoin de changer V3.3.0 suite à ce volet. Monolithe universel conservé ; les tests logiciels et la correction de diagnostic sont externes et n'impliquent aucune adoption scientifique.

La portée est celle des cas effectivement examinés. Ni Windows, ni macOS, ni un CPU Intel physique séparé n'ont été testés ici. Le nom OpenBLAS "SkylakeX" est le dispatch observé sur cet AMD, non une mesure sur une machine Intel. La stabilité numérique générale et la universalité physique demeurent non établies.
