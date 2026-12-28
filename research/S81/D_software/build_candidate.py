"""Build the narrowly scoped S81 interface candidate from exact S80 bytes."""
import hashlib,re,sys
from pathlib import Path
PARENT='0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636'

def build(parent,target):
    raw=parent.read_bytes()
    assert hashlib.sha256(raw).hexdigest()==PARENT and parent.resolve()!=target.resolve()
    text=raw.decode('utf-8')
    def change(old,new):
        nonlocal text
        assert text.count(old)==1, old[:80]
        text=text.replace(old,new,1)
    text=text.replace('3.2.6-candidate-s80','3.2.7-candidate-s81')
    change('Aucun résultat de campagne embarqué.', 'S81 : ergonomie CLI, erreurs de lecture explicites, guide intégré ; paramètres scientifiques inchangés.\nAucun résultat de campagne embarqué.')
    change("Aucun résultat de campagne embarqué. Candidature logicielle, non-validation physique.\n", """Aucun résultat de campagne embarqué. Candidature logicielle, non-validation physique.

MODE D'EMPLOI — fichier unique, Python 3.10+ ; NumPy et SciPy requis.
  python <ce_fichier.py> --help-all       Inventaire et premiers pas.
  python <ce_fichier.py> --doctor         Environnement déclaré.
  python <ce_fichier.py> --verify         Scellement, textes, registre.
  python <ce_fichier.py> --input donnees.csv --column x --axis-kind index --qualify
  Les routes F3 ou optionnelles (ex. --f3, --loupe) se placent en premier ;
  utiliser leur propre --help. Déclarer l'axe, l'ordre et les unités physiques :
  une ligne CSV ne constitue pas une mesure de temps vérifiée.

CARTE DU CODE (repères BEGIN TLOG / END TLOG) :
  01 théorie originale, formule et contrats ; 02/02A numérique et ingestion ;
  03 registre des 29 champs ; 04 nuls et incertitude ; 05–06 voies natives/axes ;
  07A outils expérimentaux ; 08 tests/CLI ; 09 F3, sémantique distincte ;
  10 interface et routes ; 11–13 multi-axes, loupe, périodicité exploratoire ;
  14–15 extensions ; 16–17 support et métrologie ; 18–19 causalité des calculs
  de préfixe et qualification numérique (pas d'inférence causale) ;
  20 géométrie F3 non ordonnée, opt-in. Les valeurs F1/F2/F3 ne sont pas
  interchangeables. Les classes expérimentales élargies restent hors moteur.
  Candidat technique distinct : aucune promotion ni étude physique implicite.
""")
    change('VERSION = "3.2.7-candidate-s81"\n',f'VERSION = "3.2.7-candidate-s81"\nS81_PARENT_SHA256 = "{PARENT}"\n')
    change('"distribution": "universal_modern_S80_candidate"','"distribution": "universal_modern_S81_candidate"')
    change('"parent_sha256": S80_PARENT_SHA256,','"parent_sha256": S81_PARENT_SHA256,\n        "s80_previous_parent_sha256": S80_PARENT_SHA256,')
    change('            and args[0]\n            not in (', '            and args[0].partition("=")[0]\n            not in (')
    change('                "--support-output",\n            )','                "--support-output",\n                "--audit-output",\n            )')
    change('description="TLog V3.1.0 — "','description=f"TLog V{VERSION} — "')
    change('        a, c, names = f3_load_csv_file(\n            q.input, q.control, q.targets.split(",") if q.targets else None\n        )', '        try:\n            a, c, names = f3_load_csv_file(\n                q.input, q.control, q.targets.split(",") if q.targets else None\n            )\n        except (OSError, ValueError, TypeError, csv.Error) as exc:\n            p.error(f"Lecture CSV F3 impossible : {exc}")')
    change('    except (ValueError, TypeError, RuntimeError, OSError, OverflowError) as exc:\n        p.error(str(exc))\n\n\ndef s80_unordered_geometry_selftest', '    except (ValueError, TypeError, RuntimeError, OSError, OverflowError, _s46_csv.Error) as exc:\n        p.error(str(exc))\n\n\ndef s80_unordered_geometry_selftest')
    change('"<html><meta charset=\'utf-8\'><title>TLog V7.1</title><pre>"','f"<html><meta charset=\'utf-8\'><title>TLog {VERSION} (F3)</title><pre>"')
    # Text-only quick start. Every entrypoint remains existing; no new estimator or science.
    change('"--selftest-all (natif complet + rapide + F3 + extensions).\\n"', '"--selftest-all (natif complet + rapide + F3 + extensions).\\n"\n                "\\nPremiers pas (remplacer NOM par le nom de votre colonne) :\\n"\n                "1. --doctor : environnement, NumPy et SciPy requis.\\n"\n                "2. --verify : intégrité du fichier, pas validation de la théorie.\\n"\n                "3. --input donnees.csv --column NOM --axis-kind index --qualify : vérifier les données.\\n"\n                "4. --qualified-battery --input donnees.csv --column NOM --order unordered : métadonnées des champs sans interprétation temporelle.\\n"\n                "5. --s80-f3-cloud --input nuage.csv --columns x,y --order unordered : géométrie directe non ordonnée.\\n"\n                "6. --loupe --help ; --multiaxis --help : analyses descriptives et options explicites.\\n"\n                "Déclarez les axes physiques et leurs unités ; les indices ne sont pas des secondes.\\n"\n                "Les sorties ne certifient ni régime, ni causalité. Les scores F1/F2/F3 ne sont pas interchangeables.\\n"')
    out=text.encode('utf-8')
    labels=re.findall(rb'(?m)^# === BEGIN TLOG ([^\r\n]+) ===\n',out)
    assert len(labels)==21
    for label in labels:
        a=b'# === BEGIN TLOG '+label+b' ===\n';b=b'# === END TLOG '+label+b' ===\n'
        assert out.count(a)==out.count(b)==1
        digest=hashlib.sha256(out[out.index(a)+len(a):out.index(b)]).hexdigest().encode()
        out,n=re.subn(rb"(?m)^    '"+re.escape(label)+rb"': '[0-9a-f]{64}',",b"    '"+label+b"': '"+digest+b"',",out);assert n==1
    m=list(re.finditer(rb"(?m)^_TLOG_SOURCE_SEAL_SHA256 = '([0-9a-f]{64})'\n",out));assert len(m)==1
    i,j=m[0].span(1); out=out[:i]+hashlib.sha256(out[:i]+b'0'*64+out[j:]).hexdigest().encode()+out[j:]
    target.write_bytes(out)
    print(hashlib.sha256(out).hexdigest())
if __name__=='__main__': build(Path(sys.argv[1]),Path(sys.argv[2]))
