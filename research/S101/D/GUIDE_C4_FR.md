# S101-D — correction de qualification C4, V3.4.3 candidate

Un fichier `.py` unique, sans campagne incorporée ni nouveau moteur. Le moteur scientifique et les 29 estimateurs restent ceux de V3.4.2. C1–C8, les nuls, les références et les routes précédentes sont maintenus. Cette version candidate corrige seulement un contournement de la qualification de résolution du proxy descriptif C4 (autocorrélation lag-1). Elle ne démontre ni ralentissement critique, ni causalité, ni universalité de la référence 4.

## Contrat du proxy

Le paramètre `proxies: true` reste opt-in. Le prétraitement de l'axe, le support causal et les lacunes sont vérifiés comme avant. Lorsque la lecture proxy C4 peut être envisagée, on vérifie l'étendue du flux brut (ou de la représentation explicitement demandée) à l'aide de `v25_resolution_contract` existant. Aucun seuil dimensionnel ou domaine particulier ajouté.

| Cas | C4 `proxies` | `proxy_qualification` (C4) |
|---|---|---|
| Valeurs constantes | vide | `NON_ESTIMABLE_CONSTANT` |
| Etendue positive inférieure ou égale au plancher numérique ou à la résolution déclarée | vide | `REFUSED_UNRESOLVED_RESOLUTION` |
| Etendue numérique non représentable malgré entrées finies | vide | `REFUSED_NUMERIC_RANGE` |
| Etendue résolue et variance des couples positive | proxy lag-1 historique inchangé | absent (compatibilité sortie) |

Le zéro mesuré d'une autocorrélation sur un support résolu n'est pas une absence de mesure. L'étendue observée finie de C1 est toujours conservée, y compris une étendue zéro; elle ne prouve pas un confinement ou une absence de dynamique physique. La qualification des 29 champs individuels n'est pas modifiée. Les mesures C1/C4 déclarées externes restent déclarées, non vérifiées.

`resolution` représente la résolution instrumentale *déclarée* en unités du flux. Si absente, seul le plancher de représentation binaire64 est utilisé. Ce plancher n'est pas une incertitude physique et ne détecte pas les biais cachés. Le statut global des 29 estimateurs et la qualification des proxies demeurent deux diagnostics de granularité différente; aucune décision de régime automatique.

## Exemple minimal

```python
import json
x = [1., 1.0000000001] * 48
req = dict(schema='tlog-h8-v1', values=x, axis=list(range(len(x))),
    axis_kind='time', axis_unit='s', value_unit='V', order='ordered',
    expected_step=1, clock_provenance='horloge declaree', source='exemple synthetique',
    backend='native', windows=[dict(name='macro', start=0, stop=len(x))],
    cutoff=len(x), resolution=1e-8, proxies=True)
with open('exemple.json','w') as f:
    json.dump(req,f)
```

```sh
python TLog_V3_4_3_Universel_Candidate.py --verify
python TLog_V3_4_3_Universel_Candidate.py --selftest-unified
python TLog_V3_4_3_Universel_Candidate.py --h8 --input exemple.json
```

Dans `windows[0].representations.raw.classes.C4`, `proxy_qualification` doit être `REFUSED_UNRESOLVED_RESOLUTION` et `proxies` vide. Le même exemple avec une alternance `[1.,2.]` et résolution 1e-8 garde l'autocorrélation descriptive négative. Aucune catégorie C7 ou C8 ne transforme automatiquement un résultat en preuve physique.
