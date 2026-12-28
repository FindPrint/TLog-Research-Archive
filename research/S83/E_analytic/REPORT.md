# S83-E — Pourquoi le détrendage doit conserver le flux original

**8/8 témoins analytiques exacts**; aucun résultat physique ni gain prédictif démontré. Ce volet ne modifie pas le monolithe ni ses textes théoriques.

Dans un ajustement affine sur l'axe déclaré t, x(t)=g(t)+r(t), avec g tendance et r résidu. On peut estimer g et r, mais ni g ni r ne certifient leur origine (instrumentale ou physique). Deux processus peuvent produire exactement x alors que l'un a pour cause la physique et l'autre un biais du capteur. Le détrendage ne crée pas une acquisition supplémentaire.

| Témoin | Résultat | Conséquence pour le contrat logiciel |
|---|---|---|
| Recomposabilité | brut=tendance+résidu exactement | garder chaque représentation et sa provenance |
| Rampe | le résidu de 1+2t vaut 0 | une vraie dynamique physique peut disparaître |
| Suffixe | ajouter deux valeurs tardives modifie la tendance passée rétrospective de 18103/330≈54,86 | jamais présenter un fit global comme prospectif |
| Causal | résultat sur le préfixe inchangé à l'ajout d'un suffixe | fit strictement passé, date de confirmation |
| Axe | pente 1 devient 9/17 avec les mêmes valeurs et trous temporels | ne pas compacter les lacunes; distinguer unité d'axe et pas |
| Modèle nul | pour 8 bruits indépendants de variance 1, énergie espérée résiduelle 6 au lieu de 8 | appliquer le même fit aux substituts et contrôler le support |
| Rupture | saut de 0→10 : résidu causal initial 10, tardif 0, brut 10 | le retour du résidu ne signifie pas retour du système |
| Invariance | pentes -62/21 et +62/21, résidus exactement identiques; changement d'unité 31/2100 | ne pas fusionner les tendances opposées, conserver et déclarer unités |

Pour le nul iid et l'ajustement des deux coefficients par moindres carrés, le résidu est Mx avec M=I−X(XᵀX)⁻¹Xᵀ. M est symétrique et idempotent de rang n−2. La covariance est M pour un bruit à covariance I. Un calibrateur qui confronte un résidu à des nuls non traités change l'hypothèse statistique (même si le code garde n). Les témoins vérifient la matrice rationnelle entière, pas uniquement sa trace. Il ne s'agit pas d'une démonstration que tout filtre retire précisément deux degrés de liberté : ce nombre dépend du modèle affine rétrospectif utilisé dans le témoin.

## Contrat de présentation
Une seule procédure de qualification, trois représentations opt-in, aucune moyenne entre ancres. Pour les fenêtres causales, les points non calculables au début restent marqués en manque de support; une série de résidus n'est analysable que sur une fenêtre contiguë commune et déclarée, avec le brut et la tendance sur exactement ce support. Un axe non ordonné, un doublon, une résolution insuffisante ou des unités incompatibles ne doivent pas entraîner un ordre inventé ou un remplissage silencieux. Les analyses rétrospectives et prospectives sont explicitement disjointes. C7 doit appliquer la même méthode au nul, C8 évaluer le support; un rejet ne démontre ni causalité ni changement de régime physique.

Rejeu : `sha256sum -c PRE_RUN.sha256`, puis `python exact_detrend.py`; le JSON doit être identique à results.json. Python standard uniquement. Ce fichier est un témoin de recherche séparé.
