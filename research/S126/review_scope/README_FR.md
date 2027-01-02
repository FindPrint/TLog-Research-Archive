# S126 — contre-vérification des archives

Les dix archives A–E (publique et privée/backup) ont été relues : CRC, chemins uniques sûrs, manifestes exhaustifs, correspondance exacte de chaque octet des membres aux sources locales approuvées. Rejeu de ce contrôle identique à l'octet près.

A publique et privée sont identiques. Seules les deux entrées NPZ A, raw.npz et son rejeu, contiennent les tableaux synthétiques déclarés : 216 observations-groupes selon les quatorze clés prévues par le générateur ; aucune autre archive ne contient de fichier de données binaire brut. Les archives D publique (12 membres) et privée (15) ont une liste d'autorisation exacte : scripts, métadonnées de source, résumés, manifestes, et deux rejeux agrégés en privé. Aucun fichier source tiers (dont les annotations .atr/.hea/.aux) ni détail individuel n'a été lu ou copié dans ces archives. Les audits ont comparé les sources agrégées uniquement. E contient seulement les signatures/expériences synthétiques, C et B les résultats et traces de leurs générateurs synthétiques.

Reproduction à partir de l'arbre complet des campagnes : python s126/root/review_scope/audit_zip_scope.py. Les compteurs d'empreintes figurent dans scope.json ; ils certifient la conformité des archives préparées, pas la validité scientifique des expériences.
