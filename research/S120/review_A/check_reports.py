#!/usr/bin/env python3
"""Verify final sealed source and independently reconcile author selftest report counts."""
import argparse,ast,hashlib,json,re,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent.parent.parent
PARENT=ROOT/'s117/E/public/TLog_V3_6_0_Universel_Candidate.py'
def sha(b):return hashlib.sha256(b).hexdigest()
def literals(path,names):
    result={}
    for node in ast.parse(path.read_text()).body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in names:
            result[node.targets[0].id]=ast.literal_eval(node.value)
    return result
def main():
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--verify',type=Path,required=True);p.add_argument('--selftest',type=Path,required=True);p.add_argument('--output',type=Path,default=HERE/'report_verification.json');a=p.parse_args()
    checks={}; names={'THEORY_ORIGINAL','THEORY_V24','V25_BATTERY_CLASSES','_TLOG_SECTION_SHA256','_TLOG_SOURCE_SEAL_SHA256'}
    parent=literals(PARENT,names);c=literals(a.candidate,names); raw=a.candidate.read_bytes()
    v=json.loads(a.verify.read_bytes());t=json.loads(a.selftest.read_bytes())
    def test(k,b): checks[k]=bool(b);assert b,k
    test('author_verify_sha_matches_raw',v['monolith_sha256']==sha(raw))
    z=re.sub(rb"(?m)(^_TLOG_SOURCE_SEAL_SHA256 = ')[0-9a-f]{64}('\n)",lambda m:m[1]+b'0'*64+m[2],raw)
    test('canonical_seal_independent',sha(z)==c['_TLOG_SOURCE_SEAL_SHA256']==v['full_source_seal']['canonical_sha256'])
    test('author_seal_report',v['full_source_seal']['verified'])
    for k in ('THEORY_ORIGINAL','THEORY_V24','V25_BATTERY_CLASSES'):
        test('unchanged_'+k,c[k]==parent[k])
    test('theory_report',v['theory_verified'] and all(x['verified'] for x in v['theory_texts'].values()))
    for label,h in c['_TLOG_SECTION_SHA256'].items():
        a1=('# === BEGIN TLOG '+label+' ===\n').encode();a2=('# === END TLOG '+label+' ===\n').encode()
        test('section_unique_'+label,raw.count(a1)==raw.count(a2)==1)
        blob=raw.split(a1)[1].split(a2)[0]
        test('section_sha_'+label,sha(blob)==h==v['sections'][label]['sha256'] and len(blob)==v['sections'][label]['bytes'] and v['sections'][label]['verified'])
    test('section_set_complete',set(v['sections'])==set(c['_TLOG_SECTION_SHA256']))
    test('all_software_tests_author_report',t['all_passed'])
    for k in ('native','fast','f3'):test('suite_'+k,t[k]['all_passed'])
    counts={k:t[k]['total'] for k in ('native','fast','f3')}
    for k,o in t['extensions'].items():
        test('extension_'+k,o['all_passed'] and o['result']['all_passed'] and o['result']['passed']==o['result']['total'])
        counts[k]=o['result']['total']
    test('parent_324_plus_S120',sum(counts.values())==324+counts['S120_conditional_inverse_certificates'])
    test('native_individual_results',len(t['native']['tests'])==t['native']['total'] and all(x['ok'] for x in t['native']['tests']))
    test('fast_individual_results',len(t['fast']['tests'])==t['fast']['total'] and all(t['fast']['tests'].values()))
    q=subprocess.run([sys.executable,str(a.candidate.resolve()),'--verify'],capture_output=True,timeout=120)
    test('fresh_verify_cli',q.returncode==0)
    rv=json.loads(q.stdout)
    test('fresh_verify_same_hash',rv['monolith_sha256']==v['monolith_sha256'] and rv['full_source_seal']==v['full_source_seal'] and rv['sections']==v['sections'])
    out={'candidate_sha256':sha(raw),'author_verify_sha256':sha(a.verify.read_bytes()),'author_selftest_sha256':sha(a.selftest.read_bytes()),'checked_sections':len(c['_TLOG_SECTION_SHA256']),'software_tests_reconciled':sum(counts.values()),'counts':counts,'checks':checks,'assertions':len(checks),'scope':'Independent source seal/section/theory and author test-report count reconciliation; full selftest run itself authored by S120-A worker, not rerun in this checker.'}
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    print('PASS',len(checks),'checks, total selftests',sum(counts.values()),'sections',out['checked_sections'])
if __name__=='__main__':main()
