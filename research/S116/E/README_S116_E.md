# S116-E — Métrologie C8 des dimensions locales en plongement

## Portée et contrat

V3.5.1 candidate conserve le fichier unique, les 29 champs et leurs familles,
la théorie originale, les moteurs natif/F3 et leurs calculs. Le registre et
les deux textes théoriques restent intacts. Ce correctif **ne calibre pas D**,
ne change pas la référence 4 et ne constitue pas un détecteur physique.

Pour le seul estimand typé `conditional_local_intrinsic_dimension` des
champs TwoNN et LevinaBickel, une dimension intrinsèque géométrique d'un
support inclus dans R^m ne peut dépasser m. Une régression ou estimation
locale à taille finie, elle, peut dépasser cette borne. Ce dépassement peut
résulter de résolution, géométrie locale non conforme, concentration
des rapports de distances, biais, échelle, support ou fluctuations.
Il ne démontre aucun mécanisme particulier. Le m comparé est le nombre
de coordonnées **effectivement construites** après adaptation de
l'embedding (pas le m nominal demandé), déduit du même prétraitement
déterministe que l'estimateur. Pour F3, certaines coordonnées standardisées
peuvent être écartées ; m reste une borne supérieure prudente, non
le rang effectif ni la dimension physique.

## Sortie principale

- Sur `--qualified-battery` et dans chaque représentation de chaque
  fenêtre H8 mono-/multi-flux, `fields.TwoNN.embedding_dimension_check` et
  `fields.LevinaBickel.embedding_dimension_check` indiquent la comparaison
  numérique au m du plongement. Les autres estimands ne reçoivent pas ce
  diagnostic. Ni une pente spectrale, ni une entropie, ni un proxy de
  géométrie différent ne sont soumis à cette comparaison.
- Le champ conserve **exactement** la valeur brute et son statut historique,
  même si `status = ABOVE_EMBEDDING_AMBIENT_BOUND` pour ce diagnostic séparé.
  `numerical_bound_conflict = true`, `excess = d-m` et m sont alors exposés.
  Les estimations d=m sont distinctes de d<m, sans écrêtage ni tolérance
  arbitraire ; même un dépassement d'un ULP est un dépassement strict
  des nombres représentés, pas une preuve statistique.
- Valeur indisponible, m absent/invalide, incohérence avec un détail de
  géométrie : diagnostic non évalué, conflit `null`, pas de fausse
  certification de conformité.
- Les deux diagnostics sont également dans
  `classes.C8.embedding_dimension_diagnostics` et l'atlas opt-in les
  reporte dans le C8 du champ et des extrémités des profils. Le SVG des
  29 champs colore en ambre le cas d>m et le nomme. Vert reste
  « disponible », jamais « physiquement validé ».
- Aucun autre nombre, contraste descriptif, profil signé, p-rang,
  correction de multiplicité, statut historique ou choix de nul n'est
  modifié. Les p-rangs ne certifient pas une dimension physique.
  Les anciens appels directs des moteurs bruts conservent leurs
  interfaces ; utiliser la voie qualifiée H8 ou `--qualified-battery`
  pour obtenir le nouveau diagnostic.

## Vérification

Parent gelé V3.5.0 R1 SHA-256 :
`8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`.
Le témoin S115 nommé (D=2 ; lambda=.08 ; kappa=.5 ; n=512 ; retour
local) est repris sans sélection a posteriori : TwoNN 13,42295239878506
pour m=6, non écrêté. La borne géométrique concerne le plongement, non D=2.
Les 111 batteries uniques du S115 sont toutes contrôlées, sans considérer
les 540 demandes dupliquées comme observations indépendantes.
Ni ce rejeu rétrospectif ni le test de logiciel ne constituent une
confirmation physique.

Le candidat R0 (ac01715992bf71e4e81b95eef03d8bffc4d73f062e90ec0d7b839e812302dc14)
a reproduit les batteries mais a échoué sur une importation manquante
dans H8 en CLI. L'erreur est corrigée dans R1 par une copie explicite
du petit dictionnaire de scalaires. Les échecs R0 sont conservés dans
les preuves privées ; R0 n'est pas une version active.

## Rejouer

Le fichier Python est autonome (NumPy/SciPy nécessaires) :
```bash
python TLog_V3_5_1_Universel_Candidate.py --verify
python TLog_V3_5_1_Universel_Candidate.py --selftest-all
python TLog_V3_5_1_Universel_Candidate.py --h8 --input requete.json --figures-dir nouveau_dossier
python TLog_V3_5_1_Universel_Candidate.py --qualified-battery --input signal.csv --column signal --backend f3 --order unordered
```

Le générateur `build_candidate.py` requiert le parent exact ainsi que les
fichiers `embedding_check.py` et `selftest_s116.py` contigus ; la compilation
et le rescellement sont effectués avant écriture exclusive. `regression.py`
requiert les entrées synthétiques gelées de S115 (profile_index.json,
batteries.json.gz), le parent et le candidat ; voir son chemin configuré
et celui de S115. Les replays S94/S95 sont des adaptations explicites
des tests S110 déjà adaptés ; seuls les noms de version et la projection
des deux nouveaux champs de diagnostic sont neutralisés pour les
comparaisons exactes historiques. Les autres assertions sont conservées.

**Limite essentielle :** « inférieur à m » n'est pas synonyme
d'estimabilité, d'un intervalle de confiance valide, d'indépendance
des observations, de bonne échelle ni de validité du modèle. Le nouveau
contrat ne s'applique pas à un nuage de dimension physique inconnue ;
il qualifie uniquement le plongement effectivement construit.

Les fixtures d'audit R1 ont elles-mêmes été corrigées : le premier test
conjoint omettait un contrôle et un flux exigés par le contrat historique ;
le deuxième avait une variable de sortie masquée par ses arguments CLI.
Le premier replay S94/S95 avait comparé les sauts de ligne de l'aide
argparse, qui diffèrent à cause de la longueur de la chaîne de version.
Le replay compare les mêmes jetons d'aide, dans le même ordre ; aucune
option n'a été retirée ni renommée. Ces révisions du banc ne modifient
pas le candidat R1 ou ses résultats scientifiques.

Pour le replay indépendant après téléchargement, reproduire l'arborescence
relative `s116/E`, `s115/root`, `s110/D/R1` (avec V3.5.0 de l'empreinte
ci-dessus), puis exécuter `python s116/E/regression.py --jobs 5`.
Les deux fichiers requis de S115 sont disponibles dans son ZIP public.
Le ZIP de S116-E contient également les scripts S94/S95 adaptés et leurs
fixtures dans `legacy_replays/` : copier V3.5.0 à la racine de
`legacy_replays/`, V3.5.1 dans ses sous-dossiers S94 et S95 et lancer
leurs scripts respectifs. Les deux monolithes restent séparés ; aucun
moteur concurrent n'est embarqué dans V3.5.1.

### Résultats R1 terminés

- SHA-256 `d221539f811ad866bb6b75ebd41e17f7b725100894f22bf4ce515369561723f5`, 1 064 954 octets, 25 sections scellées, registre 29 et théorie vérifiés ; construction rejouée à l'octet près.
- `--selftest-all` **306/306** ; dont 49 historiques natifs et 257 pour l'unifié (245 historiques + 12 nouveaux). `--selftest-unified` séparé : 257/257 également.
- Audit indépendant : 468 contrôles explicites ; 111 sorties complètes S115 identiques après retrait des seuls nouveaux diagnostics ; 3 219 valeurs/stats/contrats de champs comparés aux sorties S115 gelées ; 222 comparaisons aux dimensions de nuages reconstruits par les fonctions historiques. Conflits reproduits : 64 TwoNN, 1 LevinaBickel. Les demandes dupliquées ne sont pas prises comme observations indépendantes.
- CLI autonomes `--qualified-battery`, H8 mono-/multi-flux, atlas et export SVG testés ; leurs sorties historiques sont identiques après retrait des seuls nouveaux champs et métadonnées de version.
- Audit AST : sept fonctions d'interface/qualification changées (aucun estimateur), deux fonctions ajoutées (diagnostic et autotest), zéro fonction retirée. L'exemple SVG public met en évidence deux dépassements TwoNN d>6 sur les fenêtres méso/macro de son fixture.

Aucune mesure numérique de ce correctif n'est une validation physique.

Replays externes historiques adaptés (comparaisons sans les nouveaux champs
de diagnostic seulement) : S94 **1 581/1 581**, S95 **418/418** et voie
native conjointe S95 **11/11**.
