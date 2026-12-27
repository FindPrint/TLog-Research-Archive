"""Static source audit, no import/execution. Private hashes only; no text copied."""
import ast,argparse,hashlib,json,pathlib
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--source',type=pathlib.Path,default=ROOT/'s73/root/kit/TLog_V3_2_5_Universel_Candidate.py')
parser.add_argument('--theory-dir',type=pathlib.Path,default=ROOT/'s73/root/stage/theory')
parser.add_argument('--private-original',type=pathlib.Path)
parser.add_argument('--private-projection',type=pathlib.Path)
args=parser.parse_args();SRC=args.source;theory=args.theory_dir
ORIGINAL_SHA='e1c81f78a41a885ac3017ca0d9d1a2ab8b8a3bcd1d7bc49afcf25e8b0d60d0bb';PROJECTION_SHA='fa87334e4489d8fe0fec270eb7a049b6caf85634e55cbc4a8b6ebd4ecf12e73a'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
# Original and projection were both verified when building the audit. Public replay can
# reconstruct the registry from source hashes and recorded private provenance without either file.
if args.private_original:
 assert sha(args.private_original)==ORIGINAL_SHA and len(args.private_original.read_bytes())==19291
if args.private_projection:
 assert sha(args.private_projection)==PROJECTION_SHA
if args.private_original and args.private_projection:
 assert args.private_original.read_text().rstrip('\n')==args.private_projection.read_text().rstrip('\n')
def lit(tree,name):
 return ast.literal_eval(next(x.value for x in tree.body if isinstance(x,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in x.targets)))
src=SRC.read_text();tree=ast.parse(src)
reg=lit(tree,'_OBS_SUPPORT_REGISTRY');typed=lit(tree,'_V26_TYPED_FIELDS');classes=lit(tree,'V25_BATTERY_CLASSES')
assert sha(SRC)=='e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc'
# Operational candidate, not an engine modification. Typed primary assignment is not a physical label.
# H5 refers to the conceptual family described in the private projection, not S73 A/B variants.
rows={
'Higuchi':('H7-2','H5-1','courbe mono-échelle/multi-échelle','f3_higuchi_fd','F3 clip [1,2]; natif pente non clippée','Courbe scalaire, pas état stable.'),
'Katz':('H7-2','H5-1','ratio longueur/diamètre','f3_katz_fd','dt indice=1; z-score, pas clamp [1,2]','Sensible n/géométrie; pas longueur physique.'),
'Petrosian':('H7-2','H5-1','changements de signes','f3_petrosian_fd','formule signes non nuls; n nominal','Comptage ordinal; pas confinement.'),
'Sevcik':('H7-2','H5-1','longueur courbe carré unité','f3_sevcik_fd','minmax après z historique; constante/garde à distinguer','Dimension approchée de graphe; amplitude perdue.'),
'BoxCounting':('H7-2','H5-1','pente occupation boîtes du graphe','f3_box_counting_fd','grille max64; pente finie non clippée','Pas dimension d’état latente.'),
'DFA_Dim':('H7-2','H5-1','2-H conditionnel','f3_dfa_hurst_and_dimension','F3 alpha/h invalide refusé; natif H clamp [.01,.99]','Même source que Hurst; fGn/fBm à qualifier.'),
'PermutationEntropy':('H7-5','H5-1','entropie motifs ordinaux normalisée','f3_permutation_entropy','ordre3 retard1; ties et recouvrement','Complexité ordinale, pas dimension.'),
'CorrelationD2':('H7-3','H5-2','géométrie corrélation','f3_correlation_d2_fast','F3 pente mono-échelle (pas plateau natif), cloud c2','Theiler, emb m/tau, plateau et saturation; nul physique non déclaré.'),
'InformationD1':('H7-3','H5-2','géométrie masse/entropie','f3_information_dimension_d1','F3 proxy pente log masse local, cloud c2; natif grille','Même nom ne prouve égalité estimands.'),
'TwoNN':('H7-3','H5-2','dimension locale conditionnelle','f3_twonn_dimension','F3 colonnes standardisées, Theiler, rang .1-.9; natif géométrie et bandes distinctes','Homogénéité locale, proches voisins, non équidistance.'),
'VisibilityGraph':('H7-5','H5-2','proxy pente distribution degrés','f3_visibility_graph_dim','F3 clip [0.5,10], proxy réseau','Pas dimension de transition.'),
'FisherInfo':('H7-5','H5-2','proxy histogramme différences de racines','f3_fisher_info','F3 histogramme du z historique','Ne mesure pas métrique Fisher du paramètre de contrôle sans modèle p(x|theta).'),
'LevinaBickel':('H7-3','H5-3','dimension locale conditionnelle','f3_levina_bickel_mle','F3 colonnes standardisées, Theiler, (k−1)/moyenne logs; natif voisinages/agrégation différents','Comparer TwoNN après contrat support/métrique commun.'),
'PCAIntrinsic95':('H7-5','H5-3','nombre composantes à 95%','f3_pca_intrinsic_dimension','F3 fractionnaire colonnes standardisées; natif entier, centrage global','Rang/énergie du plongement, pas dimension fractale.'),
'LocalPCA':('H7-5','H5-3','nombre composantes local','f3_local_pca_dim','F3 sous-ensembles locaux centrés; c3','Dépend du voisinage, seuil et embedding.'),
'GraphDimension':('H7-5','H5-3','pente croissance voisinage','f3_graph_cluster_dim','F3 cloud c2; rayon et BFS spécifiques','Dépend du graphe construit.'),
'MFA_Dim':('H7-5','H5-3','composantes de partitions','f3_mfa_dim','F3 cloud c2 sous-ensembles centrés; pas MFA probabiliste universel','Partage source PCA, partition et embedding.'),
'LZ76_Witness':('H7-5','H5-3_TEMOIN','complexité dictionnaire chaîne','f3_lz76_complexity','binarisation/normalisation selon route','Proxy LZ, pas complexité de Kolmogorov exacte.'),
'SpectralBeta':('H7-5','H5-4','pente spectrale','f3_spectral_beta_null','F3 Hann et bande 5%-85% des bins admissibles; natif autre bande','Référence H7-7 via nul apparié; β ne suffit pas à chaos.'),
'SpectralR2':('H7-7','H5-4_DIAGNOSTIC','qualité fit spectre','f3_spectral_beta_null','même fit que beta, catégorie','Qualité d’ajustement, ni dimension ni état.'),
'SpectralDimension':('H7-2','H5-4_DIAGNOSTIC','dimension spectrale conditionnelle','f3_spectral_beta_null','(5−β)/2 si β∈[1,3] et R²≥.5, plage [1,2]','Hypothèse fBm, ne pas estimer d physique à partir de R² seul.'),
'SpectralDimensionBruteInfo':('H7-7','H5-4_DIAGNOSTIC','transformée algébrique non physique','f3_spectral_beta_null','(5−β)/2 même sans porte','Trace de calcul, non preuve supplémentaire.'),
'SpectralRegime':('H7-7','H5-4_DIAGNOSTIC','catégorie fit','f3_spectral_beta_null','F3 powerlaw_fbm/nonqualified_spectrum; natif catégories plus riches','Jamais une valeur numérique ni nouvelle phase.'),
'Hurst':('H7-5','H5-4','exposant mémoire conditionnel','f3_dfa_hurst_and_dimension','F3 H=2−DFA_Dim sans repli; natif repli RS possible','Témoin mémoire, secondaire H7-4; pas ralentissement sous contrôle sans oracle.'),
'HurstRS_Raw':('H7-5','H5-4_DIAGNOSTIC','exposant R/S','f3_hurst_rs_raw','R/S indépendant du DFA algébriquement, pas données indépendantes','Pas test de chaos.'),
'SampleEn':('H7-5','H5-4','entropie échantillons','f3_sample_entropy','F3 max_n=min(320,n), natif cap400; r/m/support','Complexité/prédictibilité, ni dimension ni chaos spécifique.'),
'MaxLyapunov':('H7-6','H5-4','pente locale log séparation par pas','f3_max_lyapunov_rosenstein','m<=5, tau t3; qualification s57, horloge indispensable au sens physique','Proxy fini, non exposant asymptotique, nul stochastique et contrôle voisinages.'),
'MultifractalDeltaAlpha':('H7-5','H5-4','largeur spectre MFDFA','f3_multifractal_mdfa','partage fit avec Fmax','Sensibilité q, moment/échelles et support; pas chaos.'),
'SingularityFmax':('H7-5','H5-4','maximum spectre MFDFA','f3_multifractal_mdfa','même fit que largeur','Ne pas compter indépendamment.'),
}
assert set(rows)==set(reg)==set(typed)==set(k for v in classes.values()for k in v)
names={x.name for x in tree.body if isinstance(x,ast.FunctionDef)}
f3mods={'CorrelationD2':'finite_scale_correlation_slope_proxy','InformationD1':'local_log_mass_scaling_proxy','PCAIntrinsic95':'fractional_component_count_proxy_at_95pct','VisibilityGraph':'clipped_degree_tail_slope_proxy'}
extra={
'H7-1':[{'observable':'excursion/extent','estimand':'max|x−x_ref| sur durée déclarée et unité','evidence':'étalonnage gain, référence, résolution; ne vaut pas confinement asymptotique'},{'observable':'first exit / return','estimand':'τ_E=inf{t:x∉D}, τ_R=inf{t>τ_E:x∈D}','evidence':'D et horizon gelés, états préexistants/censure, observations monotones en temps'},{'observable':'confinement/escape asymptotique','estimand':'preuve/borne de dynamique ou trajectoires et horizons croissants','evidence':'pas inférable à partir d’une seule fenêtre finie; domaine et mécanisme'}],
'H7-4':[{'observable':'taux relaxation / temps de retour','estimand':'−slope(log|δx(t)|) et τ=1/taux si modèle linéaire juste','evidence':'perturbation mesurée, seuil bruit, horloge, réplicats et temps physiques'},{'observable':'susceptibilité','estimand':'∂E[Y]/∂c pour contrôle c et réponse Y','evidence':'intervention calibrée ou hypothèses explicites, grilles et incertitude'},{'observable':'changement physique / seuil','estimand':'contraste avant/après à support identique et référence indépendante','evidence':'contrôles sans changement (drift/gain), causalité non inférée du tri'},{'observable':'variance/ACF temps physique','estimand':'croissance de dispersion ou persistance conditionnelle','evidence':'témoins couleur/bruit instrument, pas de règle universelle de criticité'}],
'H7-6':[{'observable':'λ asymptotique','estimand':'limsup_t log(||DΦ_t(x)v||/||v||)/t','evidence':'dynamique ou perturbations et norme, horloge, stabilité et non-chaos stochastique comparateurs'}],
'H7-7':[{'observable':'contrôle blanc/IID, Brownien (H=.5), IAAFT, permutation','estimand':'nul nommé et échangeabilité/contraintes spectre/valeurs qualifiées','evidence':'même support, transform estimand, budget et dépendance respectés; p-résolution et refus séparés'},{'observable':'contrat mesure','estimand':'résolution, cadence, n brut, support interne, valeurs disponibles, statut/sensibilité','evidence':'ne pas attribuer une taille effective indépendante sans modèle valide'}]
}
fields={}
for k,(h,h5,q,fn,f3,lim) in rows.items():
 assert fn in names
 fields[k]={'historic_native_class':reg[k]['class'],'H5_text_conceptual':h5,'H5_literal_native_membership':'H5-'+reg[k]['class'][1:],'H7_literal_native_membership':{'C1':'H7-2','C2':'H7-3','C3':'H7-5','C4':'H7-6'}[reg[k]['class']],'H7_typed_candidate_primary':h,'operational_quantity_fr':q,'native_contract':{'quantity_type':typed[k][0],'unit':typed[k][1],'shared_source':typed[k][2],**{x:reg[k][x] for x in ('support','guards','normalization','dependence')}},'F3_contract':{'function':fn,'quantity_type':f3mods.get(k,typed[k][0]),'unit':('fractional_components'if k=='PCAIntrinsic95'else typed[k][1]),'route_specific':f3},'evidence_limit':lim,'physical_regime_certified':False,'independent_evidence_established':False}
# Private text never serialized, only projection hash.
out={'schema':'S74-H7-candidate-v1','status':'EXPLORATORY_NOT_ADOPTED','source_monolith_sha256':sha(SRC),'public_theory_sha256':{p.name:sha(p) for p in sorted(theory.glob('TLog*.txt'))},'private_original_sha256':ORIGINAL_SHA,'private_original_size_bytes':19291,'private_projection_sha256':PROJECTION_SHA,'private_projection_hash_scope':'read projection bytes only; not original attachment SHA','field_count':len(fields),'fields':fields,'additional_observables_not_existing_29':extra,'native_classes':classes,'H5_literal_groups':{f'H5-{i}':list(classes.get(f'C{i}',[])) for i in range(1,6)},'H7_literal_groups':{h:[k for k,v in fields.items()if v['H7_literal_native_membership']==h]for h in [f'H7-{i}'for i in range(1,8)]},'H7_typed_groups':{h:[k for k,v in fields.items()if v['H7_typed_candidate_primary']==h]for h in [f'H7-{i}'for i in range(1,8)]},'named_exclusions':{'DANCo':'not implemented, no substitute claimed','Homologie persistante':'not implemented','Kolmogorov':'LZ76 only witness, not exact Kolmogorov complexity','Grassberger-Procaccia':'one D2 algorithm, not an independent vote','Fisher parametric':'histogram proxy only','dimension de Kaplan-Yorke':'requires Lyapunov spectrum, MaxLyapunov scalar not equivalent'},'Tlog_eligibility':'only same dimension estimand under qualified common support; no scalar aggregation across entropy, slope, counts, memory, categories, response, null; d_ref=4 hypothesis only'}
(P/'H7_REGISTRY.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
print('29 fields verified')
