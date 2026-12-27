"""Adversarial fixtures for S67 lightweight verifier; normal / optimized Python."""
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from urllib.parse import quote

sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"reproduce"))
import verify_lightweight as v


def digest(b):
    return hashlib.sha256(b).hexdigest()


def manifest(root, files):
    p=root/v.MANIFEST
    p.write_text("".join(f"{digest((root/n).read_bytes())}  {n}\n" for n in sorted(files)),encoding="utf-8")


class LightweightTests(unittest.TestCase):
    def test_good_and_missing_added_changed(self):
        for scenario in ("good","missing","added","hash","extra_cache"):
            with self.subTest(scenario=scenario),tempfile.TemporaryDirectory() as d:
                p=Path(d);(p/"docs").mkdir();(p/"docs/x").write_bytes(b"x")
                manifest(p,["docs/x"])
                if scenario=="good":
                    (p/".git").mkdir();(p/".git/state").write_bytes(b"metadata")
                    self.assertEqual(v.verify_tree(p),{"docs/x":digest(b"x")})
                    continue
                if scenario=="missing":(p/"docs/x").unlink()
                if scenario=="added":(p/"extra").write_bytes(b"X")
                if scenario=="hash":(p/"docs/x").write_bytes(b"y")
                if scenario=="extra_cache":
                    (p/"__pycache__").mkdir();(p/"__pycache__/x.pyc").write_bytes(b"unlisted")
                with self.assertRaises(v.VerificationError):v.verify_tree(p)

    def test_symlinks_and_fifo(self):
        for scenario in ("file_link","dir_link","manifest_link","unlisted_link","fifo"):
            with self.subTest(scenario=scenario),tempfile.TemporaryDirectory() as d:
                p=Path(d);(p/"docs").mkdir();(p/"docs/x").write_bytes(b"data")
                manifest(p,["docs/x"])
                if scenario=="file_link":
                    (p/"docs/x").rename(p/"actual")
                    (p/"docs/x").symlink_to(p/"actual")
                if scenario=="dir_link":
                    (p/"docs").rename(p/"actual")
                    (p/"docs").symlink_to(p/"actual",target_is_directory=True)
                if scenario=="manifest_link":
                    (p/v.MANIFEST).rename(p/"m")
                    (p/v.MANIFEST).symlink_to(p/"m")
                if scenario=="unlisted_link":(p/"dangling").symlink_to(p/"nonexistent")
                if scenario=="fifo":os.mkfifo(p/"pipe")
                with self.assertRaises(v.VerificationError):v.verify_tree(p)

    def test_manifest_path_and_namespace_refusals(self):
        h="a"*64
        for paths in (["../x"],["a//b"],["a/./b"],["C:/f"],["a\\b"],
                      ["a","a"],["A/a","a/b"],["a","a/x"],
                      ["é","e\u0301"],["A","a"],["a."],["CON"],[".git/x"],
                      [v.MANIFEST],["manifest_publication.sha256"]):
            with self.subTest(paths=paths),self.assertRaises(v.VerificationError):
                v.parse_manifest("".join(f"{h}  {n}\n" for n in paths).encode())
        for raw in (b"",b"notahash  x\n",b"\xff",f"{h}  a\n\n".encode()):
            with self.assertRaises(v.VerificationError):v.parse_manifest(raw)

    def test_strict_json(self):
        for b in (b'{"a":1,"a":2}',b'{"x":NaN}',b'{"x":Infinity}',b'{"x":-Infinity}',b"{",b"\xff"):
            with self.subTest(b=b),self.assertRaises(v.VerificationError):v.strict_json(b)
        self.assertEqual(v.strict_json(b'{"a":[1,null]}'),{"a":[1,None]})

    def test_map_scope_and_pointer(self):
        for case in ("good","omitted","extra","duplicate","size","sha","commit","blob","raw","release","action","target","tracked_hash","nav","duplicate_target","manifest_flag"):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as d:
                root=Path(d)/"head";history=Path(d)/"history";root.mkdir();history.mkdir()
                (root/"docs/s67").mkdir(parents=True);(root/"provenance").mkdir()
                (history/"old.md").write_bytes(b"old");(history/"a.zip").write_bytes(b"zip")
                (history/v.MANIFEST).write_bytes(b"manifest")
                (root/"provenance/old.md").write_bytes(b"old")
                (root/"provenance/manifest").write_bytes(b"manifest")
                (root/"NAV.md").write_bytes(b"nav")
                old={n:digest((history/n).read_bytes()) for n in ("old.md","a.zip",v.MANIFEST)}
                def row(n,target,kind,action):
                    return {"old_path":n,"sha256":old[n],"bytes":(history/n).stat().st_size,
                            "original_commit":v.HISTORY_COMMIT,"target":target,"target_kind":kind,"action":action,
                            "manifest_member":n!=v.MANIFEST,"navigation":"NAV.md",
                            "original_path_permalink":v.REPO+"/blob/"+v.HISTORY_COMMIT+"/"+quote(n,safe="/"),
                            "original_download_permalink":v.REPO+"/raw/"+v.HISTORY_COMMIT+"/"+quote(n,safe="/"),
                            "original_codeload":"https://codeload.github.com/FindPrint/TLog-Research-Archive/zip/"+v.HISTORY_COMMIT}
                records=[row("old.md","provenance/old.md","git_tracked_path","move"),
                         row("a.zip","assets/S45/a.zip","pinned_archive_reference","archive_pointer"),
                         row(v.MANIFEST,"provenance/manifest","git_tracked_path","history_layout")]
                records[1].update(bucket="S45",archive_reference_name="a.zip",
                    archive_file_url=records[1]["original_download_permalink"],requires_individual_reupload=False,
                    archive_tag="archive-s66-2026-12-27",archive_release_url=v.REPO+"/releases/tag/archive-s66-2026-12-27")
                if case=="omitted":records.pop()
                if case=="extra":records.append(dict(records[0],old_path="unknown"))
                if case=="duplicate":records.append(records[0].copy())
                if case=="size":records[0]["bytes"]=5
                if case=="sha":records[0]["sha256"]="0"*64
                if case=="commit":records[0]["original_commit"]="0"*40
                if case=="blob":records[0]["original_path_permalink"]="https://example.com/wrong"
                if case=="raw":records[1]["archive_file_url"]="https://example.com/wrong"
                if case=="release":records[1]["archive_tag"]="wrong"
                if case=="action":records[1]["action"]="move"
                if case=="target":records[0]["target"]="missing.txt"
                if case=="tracked_hash":(root/"provenance/old.md").write_bytes(b"modified")
                if case=="nav":records[0]["navigation"]="missing.md"
                if case=="duplicate_target":records[2]["target"]="provenance/old.md"
                if case=="manifest_flag":records[2]["manifest_member"]=True
                (root/v.MAP).write_text(json.dumps(records),encoding="utf-8")
                manifest(root,["provenance/old.md","provenance/manifest","NAV.md",v.MAP])
                rows=v.verify_tree(root)
                if case=="good":self.assertEqual(len(v.verify_map(root,history,rows,old)),3)
                else:
                    with self.assertRaises(v.VerificationError):v.verify_map(root,history,rows,old)

    def test_s68_previous_preservation(self):
        for case in ("good","missing_changed","changed_archive","old_active_missing",
                     "manifest_missing","baseline_omitted","baseline_wrong_hash"):
            with self.subTest(case=case),tempfile.TemporaryDirectory() as d:
                head=Path(d)/"head";previous=Path(d)/"previous"
                head.mkdir();previous.mkdir()
                old_content={"same.txt":b"same","changed.txt":b"old text",
                             v.OLD_ACTIVE:b"old source",v.MANIFEST:b"old manifest"}
                for n,b in old_content.items():(previous/n).write_bytes(b)
                prior={n:digest(b) for n,b in old_content.items()}
                new_content={"same.txt":b"same","changed.txt":b"new text",
                             v.PREVIOUS_LAYOUT+"changed.txt":b"old text",
                             v.OLD_ACTIVE_ARCHIVE:b"old source",
                             v.PREVIOUS_LAYOUT+v.MANIFEST:b"old manifest"}
                if case=="missing_changed":del new_content[v.PREVIOUS_LAYOUT+"changed.txt"]
                if case=="changed_archive":new_content[v.PREVIOUS_LAYOUT+"changed.txt"]=b"tampered"
                if case=="old_active_missing":del new_content[v.OLD_ACTIVE_ARCHIVE]
                if case=="manifest_missing":del new_content[v.PREVIOUS_LAYOUT+v.MANIFEST]
                for n,b in new_content.items():
                    target=head/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
                base=dict(prior)
                if case=="baseline_omitted":del base[v.MANIFEST]
                if case=="baseline_wrong_hash":base["same.txt"]="0"*64
                target=head/v.PREVIOUS_BASELINE;target.parent.mkdir(parents=True,exist_ok=True)
                target.write_text("".join(f"{h}  {n}\n" for n,h in sorted(base.items())))
                manifest(head,[*new_content,v.PREVIOUS_BASELINE])
                rows=v.verify_tree(head)
                if case=="good":
                    v.verify_previous_baseline(head,prior)
                    self.assertEqual(v.verify_previous_preservation(head,previous,rows,prior),4)
                elif case.startswith("baseline"):
                    with self.assertRaises(v.VerificationError):v.verify_previous_baseline(head,prior)
                else:
                    with self.assertRaises(v.VerificationError):v.verify_previous_preservation(head,previous,rows,prior)

    def test_s68_active_pin_and_archive(self):
        for case in ("good","wrong_R3","missing_R3","wrong_archive","old_root","other_root","wrong_map","wrong_lock"):
            with self.subTest(case=case):
                rows={v.ACTIVE:v.ACTIVE_SHA256,v.OLD_ACTIVE_ARCHIVE:v.OLD_ACTIVE_SHA256,v.LOCK:v.LOCK_SHA256}
                mp={v.OLD_ACTIVE:{"action":"history_source","target_kind":"git_tracked_path","target":v.OLD_ACTIVE_ARCHIVE}}
                if case=="wrong_R3":rows[v.ACTIVE]="0"*64
                if case=="missing_R3":del rows[v.ACTIVE]
                if case=="wrong_archive":rows[v.OLD_ACTIVE_ARCHIVE]="0"*64
                if case=="old_root":rows[v.OLD_ACTIVE]=v.OLD_ACTIVE_SHA256
                if case=="other_root":rows["TLog_V9_Universel_Candidate.py"]="1"*64
                if case=="wrong_map":mp[v.OLD_ACTIVE]["action"]="active_keep"
                if case=="wrong_lock":rows[v.LOCK]="0"*64
                if case=="good":self.assertTrue(v.verify_active_s68(Path("."),rows,mp))
                else:
                    with self.assertRaises(v.VerificationError):v.verify_active_s68(Path("."),rows,mp)


if __name__=="__main__":
    unittest.main()
