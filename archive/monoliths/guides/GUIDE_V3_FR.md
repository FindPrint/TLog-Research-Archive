# TLog V3.0 candidate — guide d'utilisation
L'outil à utiliser est **un seul fichier Python lisible**, autonome par rapport aux autres fichiers du projet. Il s'exécute hors ligne. Python 3.10+ et NumPy/SciPy sont nécessaires (testé sur l'environnement Linux Python 3.12 indiqué dans le rapport); la branche compatible historique v6.2 peut demander pandas, matplotlib, seaborn et autres bibliothèques déclarées par `--doctor`. Pas d'installation ni de téléchargement implicite, pas de fichier source compagnon. Les campagnes et leurs données ne sont pas intégrées. Les anciennes versions restent archivées, pas actives comme outils concurrents.
## 1. Vérifier puis choisir une voie
```bash
python TLog_V3_0_Universel.py --verify
python TLog_V3_0_Universel.py --doctor
python TLog_V3_0_Universel.py --capabilities
python TLog_V3_0_Universel.py --selftest-unified
python TLog_V3_0_Universel.py --selftest-all
python TLog_V3_0_Universel.py --theory-original
```
Les auto-tests démontrent des contrats de logiciel et non une validation universelle du modèle. Le manifeste permet de qualifier l'intégrité des sections et textes théoriques. Conserver l'empreinte de la distribution à côté des données, paramètres et graines.
## 2. Analyse native
```bash
python TLog_V3_0_Universel.py --mode voie1 --input donnees.csv --column signal --output f1.json
python TLog_V3_0_Universel.py --mode voie2 --input donnees.csv --column signal --strict --output f2.json
python TLog_V3_0_Universel.py --mode axe --input donnees.csv --control temperature --output axe.json
python TLog_V3_0_Universel.py --mode nuage --input nuage.npy --output nuage.json
python TLog_V3_0_Universel.py --f3 --help
```
F1 est une loupe descriptive. F2 qualifie la mesure à l'aide de nuls, d'incertitude et de contrats, sans démontrer automatiquement une stabilité ou criticité physique. F3 est explicitement une branche Blackbox, partageant le registre et la formule mais pas toutes les implémentations numériques ou supports de F1/F2. Les différences entre estimateurs ne sont pas moyennées arbitrairement. Les anciennes commandes historiques restent inventoriées, les mécanismes non portés sont nommés et motivés dans `--capabilities`.
## 3. Multi-axes
```bash
python TLog_V3_0_Universel.py --multiaxis --help
python TLog_V3_0_Universel.py --multiaxis --input donnees.csv --columns x,y,z --nulls 0 --output axes.json
```
Chaque variable mesurée devient source et cible dans les deux sens. Les axes PCA/rayon sont dérivés et descriptifs; les scores de transition ne sont pas des directions causales. Le tri sur un paramètre, même s'il est monotone, ne crée pas une chronologie. Par défaut l'échangeabilité n'est pas déclarée, donc aucune inférence par permutation. Ne déclarer `--exchangeability iid` ou `within_context` que si le plan de données le justifie; déclarer `--context-column` et `--group-column` si disponibles. Le moteur refuse les budgets insuffisants, conserve les orientations et distingue les scores descriptifs des p-valeurs ajustées Holm. Les quantiles, seuils et fenêtres ne coupent pas d'ex æquo.
## 4. Loupe multiscalaire
```bash
python TLog_V3_0_Universel.py --loupe --help
python TLog_V3_0_Universel.py --loupe --input donnees.csv --columns x,y --split 128 --widths 32,64 --refs 3,4,5 --max-batteries 256 --output loupe.json
```
Index du premier échantillon après seuil : zéro-based. Fenêtres avant, centrée et après de largeur paire explicitée, exact même nombre de points. Une fenêtre centrée recouvre les autres; jamais d'affirmation prospective. Normalisation éventuelle apprise dans la fenêtre avant, non sur données futures. Les variantes brutes et normalisées restent visibles. Déclarer `--timestamp-column t --timestamp-unit s` si une cadence physique est connue; on ne transforme pas un nombre de lignes en taille physique. Le registre 29 champs, ancres, diagnostics natifs et qualification C4 sont conservés; les contrastes opposés sont redondants et les différences algébriques ne sont pas de nouvelles informations indépendantes.
Les nuls sont désactivés par défaut. `--null-family iaaft --n-null 8` est descriptif, non une preuve au seuil 5%; `--null-family permutation --exchangeable` exige une justification d'échangeabilité, `cyclic` une invariance de groupe exacte (pas seulement de stationnarité). Augmenter le budget explicitement pour les nuls; aucune extrapolation de p-valeurs. `--weights` et `--resolutions` acceptent un objet JSON par champ/flux. `--n-values` porte des scénarios définis, sans inventer des tailles effectives. Les interactions d'ordre supérieur peuvent être explorées avec `--relation-target` et un contexte déclaré; la permutation de la cible a une déclaration indépendante.
Les voies natives complètes F1/F2 peuvent être activées pour chaque vue valide par `--native-ways` avec budget Monte-Carlo distinct (`--way-bootstrap`, `--way-iaaft`, `--way-perm`, `--max-way-mc`). Attention au coût quand on augmente le nombre de flux et de fenêtres. Les résultats à budget de nuls trop faible sont descriptifs; aucun verdict opérationnel extrapolé.
## 5. Branche périodique expérimentale
```bash
python TLog_V3_0_Universel.py --periodic-exploratory --help
python TLog_V3_0_Universel.py --periodic-exploratory --input donnees.csv --column oscillation --nulls 99 --output periodic.json
```
Un scan ajusté à des enveloppes harmoniques est proposé **uniquement à titre exploratoire**, sous des nuls approchés et conditionnels, après échecs des critères scientifiques S46. La branche ne remplace pas les nuls historiques, n'annonce pas de rupture universelle et ne prouve aucune causalité. Un refus de conclure n'est pas un succès de détection.
## 6. Hygiène d'interprétation
- Séparer la dimension effective, la dimension de plongement, l'échelle, la taille d'observation, le système, l'instrument et le régime physique.
- Dans un nuage PCA95 entier natif et PCA fractionnaire F3 ne mesurent pas exactement la même grandeur. Les paramètres de résolution et limites de voisinage doivent rester explicites.
- C4 peut porter un signal brut ou une information sur disponibilité; le contraste calculé à partir d'observables déjà connus n'ajoute pas automatiquement de l'information. Exiger la validation indépendante des relations d'ordre supérieur et des contextes.
- Ne pas appliquer un modèle diagnostique à la médecine; aucune découverte de classe physique, causalité, phase nouvelle ou traitement n'est établie par cet outil.
- La sortie est un rapport scientifique exploratoire; conserver les résultats négatifs, les décisions non estimables, la provenance et les graines.

## 7. Protection de fichiers
Les chemins d'entrée et de sortie doivent être distincts, y compris quand un
lien physique (hardlink) désigne le même fichier. Les sorties symboliques,
collisions entre sorties et écriture sur le code lui-même sont refusées. La
compatibilité historique exige un CSV d'entrée explicite et un répertoire de
sortie neuf ou vide, distinct de la source; les générateurs d'exemples refusent
d'écraser un fichier existant. Ces changements concernent l'interface, non
les résultats scientifiques. Les scripts lancés directement hors du routeur
historique peuvent ne pas bénéficier des mêmes gardes. F3 exige un CSV
rectangulaire avec en-têtes non ambigus et contrôle float64 distinct; si une
coordonnée décimale précise s'effondre lors de conversion, utiliser la voie
native de qualification temporelle ou fournir des coordonnées relatives exactes.
