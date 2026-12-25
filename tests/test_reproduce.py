"""Adversarial unit tests for the non-assert verifier. Run under normal and -O modes."""
import hashlib
from pathlib import Path
import stat
import sys
import tempfile
import unittest
import zipfile
import warnings

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "reproduce"))
import reproduce as r

def manifest(rows):
    return "".join(f"{h}  {name}\n" for name, h in rows).encode()

class VerificationTests(unittest.TestCase):
    def test_manifest_invalid(self):
        h = "a"*64
        for lines in [[("z", h)], [("../x",h)], [("a//b",h)], [("a/./b",h)],
                      [("C:/file",h)], [("a\\x",h)], [("a",h),("a",h)],
                      [("A/a",h),("a/b",h)], [("a",h),("a/x",h)],
                      [("é",h),("e\u0301",h)], [("A",h),("a",h)], [("a.","b"*64)]]:
            if lines == [("z",h)]:
                continue
            with self.subTest(lines=lines), self.assertRaises(r.VerificationError):
                r.parse_manifest(manifest(lines))
        with self.assertRaises(r.VerificationError):
            r.parse_manifest(b"notahash  a\n")

    def test_regular_archive(self):
        data=b"hello world"
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"good.zip"
            with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_STORED) as z:
                z.writestr("a/x", data)
                z.writestr(r.ZIP_MANIFEST, manifest([("a/x",hashlib.sha256(data).hexdigest())]))
            self.assertEqual(len(r.zip_rows(p)),1)
            raw=p.read_bytes().replace(data,b"HELLO WORLD",1)
            p.write_bytes(raw)
            with self.assertRaises(zipfile.BadZipFile):
                r.zip_rows(p)

    def test_detached_exact_checkpoint(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"S52_checkpoint.zip"
            payload={"evidence/a.json":b'{"ok":true}',"ORIGINAL.sha256":b'sealed original'}
            with zipfile.ZipFile(p,"w") as z:
                for n,b in payload.items(): z.writestr(n,b)
            rows={n:hashlib.sha256(b).hexdigest() for n,b in payload.items()}
            self.assertEqual(r.zip_rows(p,detached=rows),rows)
            with self.assertRaises(r.VerificationError): r.zip_rows(p)
            with self.assertRaises(r.VerificationError): r.zip_rows(p,detached={"evidence/a.json":rows["evidence/a.json"]})
            with self.assertRaises(r.VerificationError): r.zip_rows(p,detached=dict(rows,**{"ORIGINAL.sha256":"0"*64}))

    def test_malicious_archives(self):
        for case in ("escape","duplicate","casefold","symlink","unlisted","hash","file-directory"):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as d:
                p=Path(d)/"bad.zip"
                names={"escape":["../x"],"duplicate":["x","x"],"casefold":["X","x"],
                       "symlink":["x"],"unlisted":["x","y"],"hash":["x"],
                       "file-directory":["x","x/y"]}[case]
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    with zipfile.ZipFile(p,"w") as z:
                        for n in names:
                            info=zipfile.ZipInfo(n)
                            if case=="symlink":
                                info.create_system=3
                                info.external_attr=(stat.S_IFLNK|0o777)<<16
                            z.writestr(info,b"x")
                        rows=[(n,hashlib.sha256(b"x").hexdigest()) for n in names[:1]]
                        if case=="hash":
                            rows=[("x","0"*64)]
                        z.writestr(r.ZIP_MANIFEST,manifest(rows))
                with self.assertRaises(r.VerificationError):
                    r.zip_rows(p)

if __name__ == "__main__":
    unittest.main()
