# S128-F — Pourquoi deux mesures peuvent bouger à l'opposé
**Résultat exact sous hypothèses explicites.** Ce contrôle mathématique n'est ni une validation des 29 estimateurs ni une loi physique universelle. Il précise pourquoi une signature signée doit être conservée mais pourquoi la non-convergence seule ne peut pas être assimilée à une nouvelle information indépendante.

## 1. Deux signes, une même dynamique
Pour un AR(1) stationnaire x(t)=φx(t−1)+η(t), |φ|<1 et Varη=q>0, la stationnarité et les innovations indépendantes donnent S=Var x=q/(1−φ²), Cov(x(t),x(t−k))=Sφ^k. La variance de l'incrément est Var(x(t)−x(t−1))=2S(1−φ)=2q/(1+φ). Pour 0<φ<1 et q fixé, S monte tandis que la variance des incréments baisse. Elles partagent pourtant exactement la relation ratio=2(1−φ). Pour S fixé, le niveau reste constant et les incréments diminuent ; si q varie, la direction absolue n'est pas un invariant. Le temps de relaxation du modèle à pas Δt est −Δt/lnφ lorsque 0<φ<1 : un changement de cadence modifie φ sans constituer une nouvelle dynamique physique.

## 2. Bruit instrumental blanc : cinq mécanismes pour les mêmes indicateurs
Si y=x+ε, où ε est un bruit blanc indépendant d'écart-type au carré r, alors γ_y(0)=S+r, γ_y(1)=Sφ, γ_y(2)=Sφ². L'autocorrélation ordinaire ρ_1=Sφ/(S+r) n'est pas φ. À φ=1/2 et q=1 fixés, réduire r de 8 à 1/8 fait passer ρ_1 de 1/14 à 16/35, sans aucun ralentissement latent. Les variances de niveau et d'incrément changent aussi : ne pas compter ces réactions comme preuves indépendantes.

| φ vrai | q | r | Var y | lag1 normalisé | Var Δy | γ_y(2) |
|---:|---:|---:|---:|---:|---:|---:|---:|
|1/4|15/4|1|5|1/5|8|1/4|
|1/3|8/3|2|5|1/5|8|1/3|
|1/2|3/2|3|5|1/5|8|1/2|
|2/3|5/6|7/2|5|1/5|8|2/3|
|3/4|7/12|11/3|5|1/5|8|3/4|

Sous les hypothèses déclarées, si γ_y(1)≠0, φ=γ_y(2)/γ_y(1), S=γ_y(1)/φ, r=γ_y(0)−S et q=S(1−φ²). Un seul capteur et ses deux premières covariances hors zéro peuvent suffire **dans ce régime** ; en cas de 0/0, ne pas inventer un coefficient. En pratique, ces ratios peuvent être instables pour des covariances estimées près de zéro : il faut un seuil de résolution, une incertitude conjointe et un refus de qualification, non un epsilon choisi pour faire correspondre les données. Ce banc est exact en population, non une évaluation de l'estimation à longueur finie.

## 3. Bruit coloré : limite plus profonde et acquisition complémentaire
Si ε est lui-même un AR(1) indépendant de paramètre ψ et variance R, γ_y(k)=Sφ^|k|+Rψ^|k|. Échanger (φ,S) du latent avec (ψ,R) du capteur donne la même covariance pour tous lags, et dans le cas de composantes stationnaires gaussiennes centrées, la même loi de tout vecteur observé. Aucune banque d'estimateurs de ce flux unique ne peut alors distinguer universellement quel mode appartient au système ou à l'instrument. Il s'agit d'un alias d'identifiabilité, pas d'une erreur du registre.

Un second capteur z=x+ε₂ synchronisé, ses erreurs centrées indépendantes du signal et du premier capteur à tous les lags, fournit Cov(y(t),z(t−k))=Sφ^|k|. Le gain n'est pas la quantité de 29 champs mais l'information véritablement indépendante acquise. Si les capteurs copient le même bruit caché, cette propriété ne tient plus ; avec un bruit commun, l'échange précédent peut demeurer invisible. Si la cadence est paire, φ et −φ ont la même covariance échantillonnée, même avec le second capteur. Un changement déclaré de cadence peut lever l'alias, sous modèle et synchronisation valides.

## 4. Banc exact gelé
372 configurations blanches (31 coefficients, 3 innovations, 4 bruits de capteur), 256 mondes colorés, 9 219 assertions rationnelles et deux fichiers JSON identiques. Dans le banc blanc : 360/372 reconstructions φ,q,r, 12 refus explicites lorsque γ1=0 ; 42 cas adjacents de φ>0 à q fixé valident les signes opposés. 135 comparaisons à φ fixé montrent que changer r change ρ1 sans changer le ratio γ2/γ1. Dans le banc coloré : 120 paires d'alias distincts du capteur unique, les 120 séparées par la covariance croisée indépendante ; à cadence paire, 704 paires de latent distinctes ont un alias de marginale, 256 restent aliasées même avec covariance croisée. Les comptages ne sont pas des fréquences biologiques ou de terrain.

## Portée pour TLog
C4 peut recevoir des informations de plusieurs estimands et classes ; une réaction signée opposée n'est pas une indépendance, une cause ou un vote. C7 : nuls préservant les dépendances et le repère ; C8 : support, alias et résolution ; C9 : qualification métrologique ; C10 : acquisition supplémentaire pertinente. La caractérisation suppose le régime stationnaire, le modèle déclaré et des innovations appropriées, donc ne prétend pas couvrir oscillations, transitions nonstationnaires ou tous les domaines. La référence 4 et la théorie originale n'ont pas été modifiées.

Rejeu : `python ar_identifiability.py ar_identifiability_replay.json` ; `cmp ar_identifiability.json ar_identifiability_replay.json`. 
