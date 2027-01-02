# S119-F — Une question peut être identifiée sans vérifier tous les mécanismes

**Résultat mathématique conditionnel.** Les bornes d'un solveur multifidélité permettent parfois de certifier une *réponse à une question* avant de classifier tous les candidats. Cela ne rend pas le mécanisme unique et ne valide pas une dimension physique. V3.6.0 est inchangée ; sa politique d'abstention sur support incomplet reste celle publiée.

Soit un catalogue fini H, E⊆H l'ensemble exact des hypothèses compatibles avec les observations et leur incertitude déclarée, L les candidats dont la compatibilité a été démontrée, U ceux non réfutés. On suppose explicitement **L⊆E⊆U**, c'est-à-dire des tests exacts pour L et des exclusions sûres pour H∖U. Pour chaque question q:H→Y :

1. U=∅ implique E=∅ : catalogue réfuté sous les hypothèses.
2. Si q(L) contient au moins deux réponses, q(E) en contient au moins deux : ambiguïté démontrée.
3. Si L≠∅ et q(U)={y}, alors ∅≠q(L)⊆q(E)⊆{y}, donc **q(E)={y}**. Ce résultat ne demande pas L=U.
4. Si L=∅ et U≠∅, E=∅ est admissible. Même q(U) singleton ne prouve pas l'existence d'un mécanisme compatible.
5. Dans les autres cas, L est non vide et q(L) singleton tandis que q(U) contient plusieurs réponses. Les complétions E=L et E=L∪{h}, avec q(h) différent, sont toutes deux admissibles : la réponse demeure indéterminée.

La preuve utilise uniquement l'inclusion monotone d'une image d'ensemble. Les cinq conditions sont disjointes et couvrent tous les cas. Elles sont nécessaires et suffisantes pour les **informations logiques disponibles** sur E, sans supposer des restrictions supplémentaires entre hypothèses. Elles ne remplacent ni le modèle de mesure, ni un intervalle valide ni un témoin d'existence. Des seuils empiriques, une approximation de Monte-Carlo, un résultat de classement ou un grand nombre d'hypothèses échantillonnées ne prouvent pas l'inclusion.

Exemple : L={h0}, U={h0,h1,h2}, tous compatibles ou non réfutés pour une question « D<4 ? ». Si toutes trois réponses sont « oui », le signe autour de 4 est déterminé *conditionnellement à la référence, au catalogue et à l'observation*. Si h1 et h2 ont des mécanismes différents, la question mécanisme reste ouverte. Le fait d'avoir certifié la première question ne transforme pas la référence 4 en loi universelle.

## Banc exhaustif
Tous les 59 049 cas (5 hypothèses, 3 labels, toutes les fonctions q et paires L⊆U) ont été confrontés à une seconde énumération de 248 832 ensembles exacts admissibles. **Aucun désaccord**. 6 303 cas permettent une réponse unique conditionnelle, dont 3 960 alors même que L≠U. Dans 2 343 cas où q(U) est singleton, il manque cependant tout témoin exact compatible ; aucune réponse n'est certifiée. 24 180 ambiguïtés sont démontrées, 20 790 questions demeurent indéterminées, 243 catalogues sont réfutés ; les autres sont des cas de compatibilité non démontrée. Ces décomptes sont un exercice exhaustif sur un petit ensemble abstrait, **pas une fréquence de succès attendue sur les données réelles**.

Trois contre-exemples montrent qu'une borne invalide, un catalogue hors support ou un faux témoin peuvent créer une fausse certitude. C8–C10 demeurent donc essentiels : qualifier support, métrologie et acquisition, avant d'appliquer le théorème.

Rejeu : `sha256sum -c GEL_F.sha256` depuis la racine de travail où elle a été calculée, ou vérifier le hash du protocole dans le JSON ; `python certificates.py certificates_replay.json`, puis comparaison avec certificates.json. Deux résultats à l'octet près. Ce code est externe, expérimental et non intégré au monolithe.
