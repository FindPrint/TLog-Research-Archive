# Banc S29-D (analytique, pas de données physiques)

Rejeu : `sha256sum -c GEL.sha256 && python exact.py --out /tmp/s29-exact && diff -r out /tmp/s29-exact` depuis ce répertoire. Bibliothèque standard uniquement, Python 3.10+. Les fractions sont exactes, seuls les logarithmes utilisent la précision double. Toutes les masses latentes non nulles sont exportées. Le fichier JSON contient 51 contrôles explicites; les assertions de normalisation sont en plus.

**Résultats** : 8 configurations, 520 états de probabilités non nulles (certaines variables observées identiques), 14 sous-ensembles par configuration, 3 scores pour la paire ambiguë. Rejeu complet des 2 sorties identique à l'octet.
- Symétrie idéale : AB, AD, AR = 0 bit; AK, AW, KW = 1 bit. Un duplicata ou signe opposé ne change pas l'information. Les deux états latents opposés ont exactement mêmes observations AB, erreur minimale 1/2; AK ou AW résout cette construction.
- Bruit spécifique de 5 % : AB = 0 bit, AK ≈ 0,547 bit, AW ≈ 0,714 bit. AK accepte tous les cas, risque exact 9,5 % sous ce modèle.
- Bruit partagé 20 % + spécifique 5 % : AB = 0 bit, AK ≈ 0,178 bit et aucune décision sous seuil 10 % malgré un apport informatif. AW = 0,714 bit avec risque 5 %. Ajouter B à AK ne suffit pas à franchir le seuil dans ce scénario.
- Si la perturbation instrumentale est rare (10 %), une lecture du contraste ambigu apporte déjà une information probabiliste, sans identifier le mécanisme. Le consensus n'est donc pas toujours vide d'information.
- Les contradictions AB sous erreurs spécifiques symétriques indépendantes n'informent ici ni P ni I : leurs probabilités conditionnelles sont égales aux probabilités a priori. AR est toujours contradictoire sans changer l'information disponible. Ces résultats sont propres au modèle, pas une affirmation universelle sur les désaccords.

Cette construction formalise le besoin de référence lorsqu'on veut attribuer une cause; la diminution d'entropie par ajout n'est pas une décomposition PID. Deux lectures coûtent deux unités pour chaque méthode à budget égal. Ne pas comparer une troisième lecture au même budget. Les risques sont des risques **de Bayes exacts sous le modèle connu**, non des risques estimés sur des données réelles. Ce banc ne fait pas appel à T_log et sert exclusivement de contrôle mathématique indépendant du pipeline.
