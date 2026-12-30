"""Rebuild the frozen DEV-only models locally without reading a serialized model.

The public archive deliberately omits the original joblib and nested preheld ZIP.
The historical sha256 for the original fitted model remains in PREHELD_SHA256.json.
"""
import hashlib
import json
import joblib
import run

def main():
    H=run.HERE
    seal=json.loads((H/'PREHELD_SHA256.json').read_text())
    for name in ('run.py','PROTOCOL_FR.md','preheld.json'):
        assert hashlib.sha256((H/name).read_bytes()).hexdigest()==seal[name],name
    pre=json.loads((H/'preheld.json').read_text())
    models=run.fit_models(pre['dev'])
    assert run.js(run.predict(pre['cal'],models))==run.js(pre['cal_predictions'])
    # This writes a model freshly fitted from DEV, never using joblib.load.
    joblib.dump(models,H/'models.joblib',compress=3)
    actual=hashlib.sha256((H/'models.joblib').read_bytes()).hexdigest()
    expected=seal['models.joblib']
    assert actual==expected,(actual,expected)
    print('DEV model reproduced byte-exact; CAL predictions identical:',actual)
if __name__=='__main__':main()
