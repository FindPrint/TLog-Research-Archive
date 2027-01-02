# S117-E — Catalogue inverse fini multi-niveaux, multi-questions

**Candidat logiciel unique V3.6.0 ; aucune nouvelle loi universelle,
classe physique, causalité ou prédiction certifiée.** La définition des
classes historiques C1–C8, la formule, le registre des 29 mesures, la
qualification C8 de V3.5.1 et les deux moteurs natif/F3 sont conservés.

Parent exact V3.5.1 SHA-256 :
`d221539f811ad866bb6b75ebd41e17f7b725100894f22bf4ce515369561723f5`.

Candidat R2 :
`4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a`,
1 096 203 octets. R0 avait une limite de 256 hypothèses ; R1 élargit
le catalogue et corrige les libellés des méta-rôles candidats ; R2 borne
également le volume des projections par question et l'aperçu SVG.
Les deux brouillons précédents restent distincts et ne sont pas
présentés comme des versions testées intégralement.

## 1. Objet : distinguer rigoureusement les explications compatibles

Pour chaque hypothèse h d'un **catalogue fini explicitement déclaré**,
et chaque coordonnée i, l'utilisateur fournit un ensemble prédit P(h,i).
Les coordonnées observées fournissent, si elles sont qualifiées et
disponibles au seuil, des ensembles O(i). Un ensemble est soit un intervalle
numérique fermé [a,b], soit un ensemble fini non vide de catégories.

Pour une vue V de coordonnées, on exclut h **seulement** si au moins
une coordonnée qualifiée i dans V satisfait :

    P(h,i) ∩ O(i) = ∅.

Les autres hypothèses restent non exclues. Lorsque toutes les
coordonnées de V ont été comparées et leurs intersections sont non
vides, h est "COMPATIBLE_ALL_DECLARED_COORDINATES_TESTED". Si une
observation ou prédiction est non établie, la compatibilité n'est pas
prouvée : h reste "NOT_EXCLUDED_UNRESOLVED_SUPPORT". Les motifs sont
nommés pour chaque hypothèse et coordonnée ; aucune valeur manquante
n'est remplacée par zéro, aucune coordonnée n'est retirée silencieusement.

Cette décision est exacte **pour les produits cartésiens déclarés** :
elle ne teste pas les corrélations, contraintes jointes latentes, dépendances
entre estimateurs ni la faisabilité d'un mécanisme réel hors de ce modèle
rectangulaire. Un intervalle dit déclaré n'est pas un IC statistique
calibré par TLog. Le statut `OUT_OF_CATALOG_GIVEN_QUALIFIED_CONSTRAINTS`
signifie qu'aucune hypothèse fournie n'est compatible avec les seules
contraintes qualifiées, pas qu'une nouvelle classe physique est découverte.

Les classes et "méta-rôles" restent distincts : le C8 historique est
conservé. Pour le cadre exploratoire uniquement :

- **C8 candidat** : observabilité et séparabilité du catalogue fini.
- **C9 candidat** : qualification métrologique/résolution, défauts
  de support, disponibilité, indépendance déclarée et non vérifiée.
- **C10 candidat** : discrimination prospective par une acquisition
  proposée, sans sélection physique, coût optimisé ou intervention réalisée.

Ces trois rôles sont des mentions de rapport, **pas trois nouvelles
classes d'estimateurs**. Les historiques TwoNN/LevinaBickel conservent
notamment la valeur brute et leur diagnostic d>m ; aucune cause du
dépassement n'est automatiquement attribuée.

## 2. Multi-niveaux et plusieurs questions

Une coordonnée porte obligatoirement un identifiant littéral unique,
un niveau, une échelle, un rôle, le champ (nom historique ou null),
le backend, l'estimand, l'unité, le type et le support déclaré.
L'utilisateur peut ainsi déclarer les 29 champs à différentes échelles,
sur chacun des rôles et des niveaux, sans moyenne, sans imposer leur
accord et sans assimilation arbitraire de grandeurs différentes.
L'outil vérifie que les champs historiques correspondent à leur contrat
typé **spécifique au backend** (natif ou F3) ; le champ externe null
utilise backend external. Les prédictions sont coordonnées à ces
définitions par identifiant. Les unités et les étiquettes sont de
simples déclarations ; l'outil ne s'assure pas de leur vérité physique.

Les vues sont des objets nommés contenant des coordonnées locales
et une liste `extends` de vues parentes. Toutes les coordonnées des
parents sont incluses par union exacte ; les vues sans parent sont
indépendantes en termes de calcul, pas indépendantes statistiquement.
Les cycles, doublons, références inconnues sont refusés. Une vue
cumulative ne peut jamais rajouter un candidat déjà exclu par une
vue parente. L'ordre textuel des vues et hypothèses n'a pas cet effet :
seul le graphe explicitement déclaré impose l'inclusion. Aucun ordre
temporel ni cascade n'est inféré.

Les questions sont des identifiants, par exemple mécanisme, transport,
acquisition ou régime supposé. Chaque hypothèse porte **une étiquette
déclarée pour chacune**. Toutes les questions projettent le même ensemble
exact de candidats non exclus. Elles peuvent avoir des réponses distinctes :
deux hypothèses peuvent partager le transport mais avoir des mécanismes
différents. Les étiquettes compatibles sont toutes retournées avec les
identifiants des hypothèses correspondantes. Aucune moyenne ou vote ne
transforme une pluralité de classes en verdict automatique.

Un candidat unique ou une étiquette unique n'est rapporté comme tel
qu'en présence de support complet des candidats retenus, et avec le statut
`CONDITIONAL_SINGLETON_NOT_CERTIFIED` ou
`CONDITIONAL_SINGLE_LABEL_NOT_CERTIFIED`. S'il manque du support à
un seul candidat encore non exclu, le statut est
`ABSTAIN_INCOMPLETE_SUPPORT`, même si l'étiquette projetée est unique.
Aucune généralisation à des hypothèses absentes du catalogue.

## 3. Monte Carlo et acquisition (options séparées)

L'option `mc: {draws, seed}` ordonne les identifiants du catalogue
par SHA-256 de la graine et de l'identifiant, puis sélectionne un
sous-ensemble sans remise, reproductible et invariant à l'ordre
d'entrée. C'est un **diagnostic pseudo-aléatoire de sous-échantillonnage
d'un catalogue** ; il n'est ni une simulation physique de Monte Carlo,
ni un échantillonnage posterior, ni un estimateur de probabilité.
L'énumération exacte reste exécutée pour tous les candidats. Les
identifiants retenus par le sous-échantillon et ceux ratés, les
étiquettes touchées et manquées ainsi que les comptes de couverture sont
affichés par vue. Ni un sous-échantillon vide, ni un singleton MC
n'autorise une exclusion, une probabilité ou un verdict.

Les coordonnées `acquisition_candidates` forment un **menu déclaré**
de mesures hypothétiques. On compte parmi les candidats non exclus
les paires dont les ensembles prédits pour chaque nouvelle coordonnée
sont disjoints, ceux dont le support manque, et les paires d'étiquettes
différentes distinguables conditionnellement pour chaque question.
Une coordonnée déjà observée et qualifiée n'est pas présumée nouvelle.
L'accès à la mesure, son coût, sa réalisation et son résultat ne sont
pas vérifiés ; une paire disjointe n'autorise aucun classement causal
ou universel. Le menu hors budget retourne `REFUSED_PAIR_WORK_BUDGET`
**sans modifier les réponses exactes aux questions**.

La causalité reste `NOT_ESTABLISHED` : des modèles d'intervention
peuvent être nommés dans le catalogue par l'utilisateur, mais l'outil
n'exécute aucune opération do(), aucun mécanisme causal ajusté et
aucune preuve de causalité à partir de corrélations.

## 4. Interface CLI et intégration H8

Python 3.10+, NumPy et SciPy. Le fichier Python est autonome, sans
campagnes embarquées.

```bash
python TLog_V3_6_0_Universel_Candidate.py --verify
python TLog_V3_6_0_Universel_Candidate.py --selftest-all
python TLog_V3_6_0_Universel_Candidate.py --inverse-catalog --input example_inverse_catalog.json
python TLog_V3_6_0_Universel_Candidate.py --inverse-catalog --input example_inverse_catalog.json --output nouveau_resultat.json
```

Le fichier exemple contient des données synthétiques avec aliases
et un paquet futur explicitement indisponible ; voir son résultat.
Le catalogue peut également être intégré, sans recalcul des 29 mesures,
dans une requête H8 mono-flux ou multi-flux existante :

```json
"observability": {
  "schema": "tlog-h8-observability-v1",
  "inverse_catalog": { "...": "contenu complet du fichier catalogue" }
}
```

L'objet ci-dessus est un fragment explicatif, non un fichier d'entrée.
Remplacer sa valeur par le JSON catalogue complet ; le
`cutoff_exclusive` du catalogue doit égaler le `cutoff` explicite H8.
Pour le multi-flux, garder la déclaration conjointe axe, cible, contrôles,
flux de H8. Le résultat inverse est toujours dans l'observabilité
optionnelle. Il utilise les **paquets d'observations externes déclarés**
dans le catalogue ; il ne lie pas automatiquement ces paquets aux
valeurs H8, n'utilise pas les rôles cible/contrôle comme étiquettes
de vérité, ne suppose pas une disponibilité future et ne valide pas
l'indépendance. Si H8 refuse le support conjoint mais que le catalogue
déclaré est disponible, ces deux résultats restent explicitement
séparés ; le catalogue ne répare ni ne blanchit le refus H8.

Les paquets observés contiennent obligatoirement `status`,
`provenance`, `available_at_exclusive`, `resolution_declared`
et `independence_declared`. En cas de paquet futur (seuil dépassé),
sa borne n'est ni convertie en nombre ni exportée. Sans déclaration
de résolution l'observation est non qualifiée ; sans borne ou statut
établi, elle est non résolue ; utiliser `not_established` sans
bornes pour absence explicite. Pour un paquet déclaré numérique,
fournir `bounds: [lower,upper]` ; pour une catégorie,
`categories: ["..."]`. Les prédictions ont un statut et une provenance,
et la même forme de borne. Les nombres JSON décodés gardent leur valeur
binaire exacte ; les chaînes décimales explicites gardent leur valeur
rationnelle décimale exacte. Pas de tolérance, pas d'arrondi caché.
Les booléens, bornes inversées, clés inconnues, types incompatibles,
JSON non standard et doublons sont refusés. La provenance et le gel
avant observation restent déclarés et non indépendamment vérifiés.
Les exports JSON sont exclusifs, n'écrasent aucun fichier ; le SVG H8
optionnel expose des résumés de vues/questions, les listes complètes
restent dans le JSON.

Limites : 16 384 hypothèses au maximum, 128 coordonnées, 16 vues,
16 questions, 16 coordonnées d'acquisition ; 262 144 cellules de
matrice, 1 000 000 comparaisons vue-coordonnée, 131 072 lignes
candidat-vue, 262 144 slots de projection de question, 1 000 000 paires
acquisition. Limites de lecture JSON H8 héritées (64 MiB). Dépassement
du budget principal : refus explicite, jamais énumération tronquée.
Dépassement du seul budget acquisition : diagnostic refusé, résultat
inverse exact maintenu.

## 5. Vérifications et limites

- 18 nouveaux autotests intégrés ; `--selftest-unified` 275/275 ;
  `--selftest-all` 324/324 incluant 49 natifs historiques.
- 12 886 assertions externes : 80 catalogues randomisés avec oracle
  indépendant d'ensembles/rectangles, 6 batteries complètes historiques
  exactes (2 backends, 3 signaux), 174 contrats typés exacts et 58
  coordonnées (tous les 29 champs, deux backends). Requêtes réelles
  CLI, H8 mono-flux et H8 quatre rôles avec axe/cible/contrôle/flux,
  parité complète des sorties historiques sans l'option et après
  retrait du seul rapport opt-in, hors métadonnées de version.
  Tests de support futur, JSON strict, non-écrasement, chaînes décimales
  exactes distinctes du float binaire, alias MC, catégories et SVG.
- Sur un **banc logiciel synthétique de 11 520 hypothèses**, la première
  vue retient toutes les 11 520 et la vue conjointe 5 760 exactement.
  Une sélection MC de 32 en rate 11 488 dans la première vue et ne modifie
  aucun résultat exact. Le menu prospectif excède le budget de paires :
  refus séparé sans perdre les questions. Il ne s'agit pas du banc physique
  S117-A et aucune propriété scientifique n'est déduite de ce seul test.
- AST : aucun estimateur modifié, aucun objet de théorie ou du registre
  modifié. Le contrat typé natif/F3 existant est déplacé mécaniquement
  dans une fonction partagée pour éviter deux implémentations concurrentes.
  Les autres modifications sont limitées à la nouvelle interface
  et à l'ajout opt-in. Le fichier d'origine reste vérifiable.

Le build nécessite le parent de l'empreinte ci-dessus, les fragments
`inverse_catalog.py`, `selftest_s117.py` et `build_candidate.py`.
Il rescellera le candidat et refusera d'écraser une sortie existante.
Le script `regression.py` utilise le parent depuis
`s116/E/public` et le candidat dans `s117/E` ; les tests externes
S94/S95 sont repris explicitement avec un seul nouveau chemin CLI
et les métadonnées de version adaptées.

Replay S116 supplémentaire : 111/111 batteries S115 uniques complètement
identiques entre V3.5.1 et V3.6.0, soit 3 219 champs et 222 diagnostics C8,
dont les 64 dépassements TwoNN et l'unique LevinaBickel conservés. Le script
`s116_replay.py` requiert `s115/root/profile_index.json` (source publique
S115) et le parent/candidat exacts, dans l'arborescence de calcul.
Les valeurs et rapports bruts n'ont donc pas été modifiés par le nouveau
contrat. Les deux fichiers théoriques, le registre et 25 sections
scellées sont vérifiés ; le build R2 a été rejoué à l'octet près.

Tests historiques CLI/propriétés supplémentaires, adaptés uniquement pour
la nouvelle route et les versions : S94 1 581/1 581, S95 418/418,
S95 natif conjoint 11/11. Les diagnostics S116 sont inclus dans la
comparaison, non retirés. Les 27 anciennes routes gardent leurs options
(tous jetons d'aide identiques modulo la version/retours de ligne) et
la route inverse est testée séparément. Les fixtures et replays adaptés
sont joints dans `legacy_replays` ; placer le parent V3.5.1 à leur
racine et V3.6.0 dans leurs sous-dossiers S94 et S95.
