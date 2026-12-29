# S90-EI — Audit indépendant de l'axe numérique
Préfixer les attentes avant candidat. V3.3.1 est la référence immuable. Vérifier que deux axes entiers précisément distincts ne deviennent pas identiques après arrondi de l'origine, et que les supports hors plage flottante ne sont pas déclarés qualifiés. Le test n'exige pas de nouvelle causalité ou de conversion d'unités automatique. 
1. 64 valeurs finies, axes entiers croissants de pas 128, origines 0, +10^18 et -10^18. Décalages exacts de 0, 1, -1, 32 et 129; tolérances 0, 1, 31, 128 et 129. Attendu : max_skew = |décalage| et QUALIFIED si et seulement si |décalage| ≤ tolérance. 
2. Progressions 64 points à grande origine de pas 1, 3, 128 et 1000. Attendu durée 63 pas, écart maximum et médiane égaux au pas, ordre croissant, support qualifié.
3. Deux axes identiques à plage supérieure à float64 maximale; pas de QUALIFIED, aucun inf/nan en JSON.
4. Préserver contrats historiques sur coordonnées usuelles, masque des observations manquantes, mismatch longueur, non-monotonie, horloge manquante, gap_limit, axes externes non temporels.
5. Sur la candidate, identité par AST de tous les estimateurs et deux textes théoriques et tests par CLI réellement utilisée. La finitude d'un support n'implique ni indépendance physique, ni alignement causal, ni même unité, sauf déclaration vérifiable.
