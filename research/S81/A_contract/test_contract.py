"""Contrôles de construction indépendants, hors banque prospective."""
import copy
from contract_validator import validate

record={"axis":{"kind":"time","unit":"s","source":"fixture"},
"support":{"coordinates":[1.,2.,4.],"n_nominal":3,"n_retained":3,"n_effective":None},
"dimension":{"spatial_D":None,"fractal_d":None,"embedding_m":2},
"response":{"quantity":"test","unit":"1","values":[1.,2.,3.]},
"reference":{"policy":"dev_calibrated","fit_sha256":"0"*64,"source":"fixture","quantity":"test","unit":"1","values":[1.,1.,1.]},
"interaction":{"identifiability":"unknown"},"C7":{"null_name":"fixture","calibration_source":"fixture"}}

checks=[("support","n_retained",4,"SUPPORT_UNQUALIFIED"),("axis","unit","banana","AXIS_UNQUALIFIED"),
("dimension","fractal_d",2,"FRACTAL_DIMENSION_UNQUALIFIED"),("dimension","embedding_m",0,"EMBEDDING_UNQUALIFIED"),
("response","unit","x","INCOMMENSURABLE_RESPONSE"),("reference","fit_sha256","bad","DEV_REFERENCE_NOT_SEALED"),
("interaction","identifiability","nonidentifiable","NONIDENTIFIABLE"),("C7","null_name","","NULL_UNQUALIFIED"),
("support","coordinates",[1,2,10**1000],"SUPPORT_UNQUALIFIED"),("support","n_effective",1.5,"EFFECTIVE_COUNT_UNJUSTIFIED"),
("support","coordinates",[1,1,2],"SUPPORT_UNQUALIFIED")]
assert validate(record)["status"]=="CONTRACT_CONSISTENT"
for section,key,value,reason in checks:
    bad=copy.deepcopy(record); bad[section][key]=value
    assert reason in validate(bad)["reasons"]
assert validate(None)["status"]=="ABSTAIN"
print(f"{len(checks)+2}/{len(checks)+2}")
