# S122-C — Inverse Markov, acquisition conditionnelle et poids stationnaire w

**Conclusion :** deux portes sur quatre passent (G1 et G4). Le poids stationnaire a une interprétation mathématique précise, mais il ne constitue ni une loi physique universelle, ni une mesure indépendante de la masse stationnaire qui le définit. Le plan adaptatif MC n'apporte pas de supériorité sur une politique simple, et un effet causal supposé peut être faux malgré des observations compatibles.

## 1. Équations et identifiabilité

Chaîne à deux états : P(X,Y)=p, P(Y,X)=q, p,q>0; distribution stationnaire πX=q/(p+q), πY=p/(p+q). Le rapport w=πX/πY=q/p est sans unité et mesurable à partir d'une **calibration indépendante** de rencontres stationnaires. Il ne s'agit pas d'un poids ajusté à une issue ni d'une dimension. Par exemple (p,q)=(1/8,1/8), (2/8,2/8), (3/8,3/8) donnent tous w=1, mais des vitesses de transition différentes p+q=1/4,1/2,3/4. Aucune observation stationnaire ne sépare ces trois cas. Il faut mesurer des transitions, et distinguer une transition observée conditionnée sur X de l'action simulée do(p→p/2).

Pour n=256 tirages indépendants, l'intervalle Hoeffding [l,u] sur πX est construit avec alpha/6, puis w appartient à [l/(1−l),u/(1−u)] (borne supérieure non finie si u=1). Cette transformation monotone ne crée aucune information; ne pas compter πX et w comme deux observations indépendantes. Elle suppose un support stationnaire et des tirages indépendants, non une série autocorrélée, et ne vaut pas en général pour un contexte déplacé ou un P* hors modèle. Les intervalles couvrent les six paquets potentiels d'une réalisation par union de bornes; le choix des paquets ne justifie pas six confirmations indépendantes. Il ne s'agit pas d'intervalles sur une moyenne inter-ancres.

## 2. Banc et coût

64 groupes DEV, 320 HELD, 40 par condition. 1024 et 5120 décisions appariées, soit 16 politiques/menus/plafonds par groupe. Modèle discret de 9 hypothèses (probabilités 1/8,2/8,3/8), quatre questions (orientation de la masse, vitesse, transition p, effet potentiel du modèle d'action). Conditions: uniforme, non uniforme, calibration absente, calibration déclarée non stationnaire, transfert caché, P* incomplet déclaré, P* hors grille caché, action cachée mal spécifiée. Tests synthétiques; aucune série réelle ni preuve d'invariance clinique. Le scénario déclaré non stationnaire utilise un mélange de calibration, pas une rupture observée réelle.

La politique simple est un ordre préfixé par question; fixe et aléatoire sont des comparateurs; MC adaptatif estime le pire nombre de labels sur au plus 4 hypothèses pour planifier le prochain paquet. Tous les ensembles de compatibilité sont ensuite calculés exactement, sans sous-échantillonner. Les coûts sont les unités déclarées des tâches dominantes : achat des paquets (y compris calibration), accès, qualification, prédictions, comparaisons, projection, planification prospective. Les calculs de plan non utilisés restent payés, mais le tri et la gestion de mémoire/scores expérimentaux ne sont pas comptés, et le calcul de la fonction de coût lui-même n'est pas un prix monétaire. Le plafond est égal, pas la dépense obtenue. Un choix MC non retenu ne devient pas une garantie. Les paramètres, graines, coûts et portes ont été gelés avant les données HELD.

## 3. Résultats et portes

| Politique, nominal, plafond 3600, action disponible | Bonnes réponses /80 | Fausses | Coût moyen |
|---|---:|---:|---:|
| Fixe |78|0|860,35|
| Simple |78|0|773,68|
| Aléatoire |78|0|879,98|
| MC adaptatif |76|0|1908,66|

G1 (rétention vraie hypothèse nominale et absence de faux label compatible) passe: toutes les configurations nominales retiennent la vraie hypothèse. G2 MC dépasse simple d'au moins 5 points sans hausse de coût: **échoue**, −2/80 bonnes réponses, coût ×2,47. G3 effet potentiel modèle mieux identifié par accès action: **échoue**, 20/20 sur les questions d'effet nominal pour chaque méthode avec ou sans accès action à haut plafond. Ce résultat est attendu lorsque le paramètre p identifié observationnellement suffit à calculer l'effet *supposé* −p/2; ce n'est pas l'apprentissage d'un effet causal inconnu. G4 passe, P* inconnu déclaré ne donne aucun certificat, calibration non stationnaire connue est conservée et refusée. Une nouvelle observation contemporaine est permise dans ce dernier cas.

Les 80 calibrations nominales couvrent 80/80 valeurs πX et w vraies; toutes ont une borne supérieure w finie dans ce banc. Largeur moyenne intervalle de w: 0,831 uniforme et 1,394 non uniforme. Remplacer l'intervalle par la projection ponctuelle de π sur la valeur du catalogue la plus proche exclut la vraie hypothèse 8/40 uniformes et 5/40 non uniformes (13/80). Ne pas présenter ce contrôle exploratoire comme une validation universelle des enveloppes. Sous transfert caché, couverture de la calibration 16/40 seulement: la confiance nominale ne corrige pas un changement de support.

À haut plafond simple, transfert stationnaire caché: 21/40 bonnes réponses, 13/40 fausses, vraie hypothèse retenue 15/40. P* hors grille caché: 12 bonnes réponses de labels, 24 fausses, aucun vrai état de catalogue possible. Les labels catégoriels peuvent coïncider avec une valeur vraie même sans véritable hypothèse; aucun certificat physique admis.

Le contre-exemple d'action mal spécifiée impose en simulation do(p→3p/4), effet réel −p/4, alors que le catalogue suppose −p/2. Sur les 10 groupes à question effet par politique, haut plafond et intervention accessible, le code de campagne mesure les labels **du modèle déclaré**, non l'effet observé réel. Un contre-audit distinct recalcule l'effet simulé véritable: zéro correcte pour toutes les politiques, 9/10 faux effets pour simple et MC, 10/10 pour fixe/random; les autres s'abstiennent. Simple a acquis le paquet d'action 8/10, MC 6/10, random 2/10, fixe 0/10. Une acquisition disponible/essayée n'implique donc pas validation de l'hypothèse d'action, et le certificat logique conditionnel ne garantit rien hors enveloppe. Cette séparation des deux cibles est délibérément conservée dans audit.json.

## 4. Contrôle logiciel et reproduction

V3.6.1 gelée SHA256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732. Trois témoins réels --inverse-catalog, strict JSON et rejeux exacts: nominal, transfert caché avec fausse réponse, catalogue incomplet déclaré. L'ajout de w dérivé du même paquet de calibration conserve exactement l'ensemble U de π; le support redondant est explicitement déclaré, pas présenté comme indépendant. Le verdict de causalité reste NOT_ESTABLISHED. Les vues finales sont identiques à l'oracle discret de la campagne. Aucun noyau changé.

Audit indépendant: 126 147 assertions, contrôle des intervalles, équivalence de projection π/w, exactitude des ensembles, bornes de budget, accès intervention, labels et mesures; les six sorties DEV/HELD sont identiques à l'octet près entre collecte et rejeu. Les compteurs sont des vérifications, non des sujets indépendants.

    python campaign.py --cohort DEV --output private/DEV
    python campaign.py --cohort HELD --output private/HELD
    python campaign.py --cohort DEV --output private/replay_DEV
    python campaign.py --cohort HELD --output private/replay_HELD
    python audit.py --private private --output audit_replay.json
    python plot.py --audit audit_replay.json --output markov_replay.svg
    OPENBLAS_NUM_THREADS=1 python cli_check.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --rows private/HELD/rows.json --output cli_replay

Toutes les données sont simulées, aucun individu ni fichier tiers. Les traces et générateurs sont régénérables; la distinction C8 (identifiabilité), C9 (qualité de calibration et support), C10 (accès/acquisition) reste candidate, aucune classe ni valeur 4 nouvelle n'est validée.

**Précision sur L et U.** Dans cette campagne, l'enveloppe d'observation issue de Hoeffding est une région de confiance probabiliste : le L=U du calcul d'intersection représente les hypothèses **non rejetées statistiquement par ces intervalles**. Il ne démontre pas que la probabilité vraie se situe avec certitude dans la région, ni qu'un état compatible existe physiquement. Les portes nominales sont descriptives sur une réserve synthétique. Les trois appels V3.6.1 exercent séparément le contrat logique conditionnel sur les intervalles déclarés; son résultat exact pour ce contrat n'établit pas la vérité déterministe des bornes statistiques. Le cas P* caché est volontairement hors catalogue: aucun état vrai ne peut être retenu et un label éventuellement correct ne répare pas cette absence. L'effet potentiel connu dans le modèle n'est pas estimé causalement par les données observationnelles.
