# Exemple d'utilisation H8 en une commande
Exemple exclusivement logiciel et synthétique : signal sinusoïdal composé de 128 lectures, axes et unités déclarés, F3, fenêtres [0,48), [0,80), [0,128), nuls par permutation B=3. Une permutation n'est pas un modèle nul physique approprié à tout signal périodique; ici le faible B impose p minimale bilatérale .5, aucune preuve de significativité. On peut substituer des séries de référence déclarées, en conservant axes et support selon le contrat.
Copier H8_EXAMPLE.json et le monolithe autonome V3.4.0 final dans un même répertoire puis lancer :

    python TLog_V3_4_0_Universel_Candidate.py --h8 --input H8_EXAMPLE.json --output rapport.json

Le code refuse de réécrire un fichier existant. Le résultat livré H8_EXAMPLE_RESULT.json est la sortie réellement exécutée, pas un modèle de rapport fabriqué. Chaque fenêtre contient exactement les classes C1–C8 et les 29 estimateurs typés, 7+5+6+11 pour C2/C3/C5/C6 ; C1 et C4 restent non estimables faute de mesures directes déclarées. C7 porte les références et rangs adaptatifs, pas une dimension commune, C8 qualifie le support par champ. La référence 4 historique est une hypothèse; d=3,n=16 sont explicitement donnés par le témoin, Tlog=-ln(16), pas une inférence à partir du signal. Le comparateur nommé est déclaré seul, non évalué.
Voir GUIDE_V340_FR.md pour les axes, valeurs et références, l'import CSV strict et les nuls externes. Les trois fenêtres sont des supports choisis, pas une preuve de micro/méso/macro physique.
