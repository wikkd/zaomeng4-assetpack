#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_assetpack.py �� У�� ZC4-ASSET-20261222-01 �زİ�/��ѹ�����

�÷�:
  python -I verify_assetpack.py <��.zip>               # У�� zip ��ȫ���ļ� SHA-256
  python -I verify_assetpack.py <��ѹ��Ĳֿ��Ŀ¼>     # У������ϵ� zm4/assets ��
  python -I verify_assetpack.py <��.zip> --extract <Ŀ¼>  # �Ƚ�ѹ��У��

���� 0 = ȫ��ͨ����1 = ��ȱʧ/����/��ϣ������
"""
import hashlib
import os
import sys
import zipfile


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def parse_sums(text):
    out = {}
    for line in text.splitlines():
        if not line.strip():
            continue
        h, p = line.split("  ", 1)
        out[p.strip()] = h.strip()
    return out


def verify_zip(path, extract_to=None):
    zf = zipfile.ZipFile(path)
    names = zf.namelist()
    if "SHA256SUMS.txt" not in names:
        print("FAIL: zip ��ȱ SHA256SUMS.txt")
        return 1
    sums = parse_sums(zf.read("SHA256SUMS.txt").decode("utf-8"))
    bad = []; missing = []; checked = 0
    if extract_to:
        os.makedirs(extract_to, exist_ok=True)
        for n in names:
            dest = os.path.join(extract_to, *n.split("/"))
            if n.endswith("/"):
                os.makedirs(dest, exist_ok=True); continue
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with zf.open(n) as f, open(dest, "wb") as g:
                while True:
                    chunk = f.read(1 << 20)
                    if not chunk:
                        break
                    g.write(chunk)
    for n in names:
        if n.endswith("/") or n == "SHA256SUMS.txt":
            continue
        want = sums.get(n)
        if want is None:
            # 3 ��Ԫ�����ļ����� SHA256SUMS���䱾����ѹ���� SHA-256 ���ǣ�
            if n in ("README.md", "PACK_INFO.json", "verify_assetpack.py"):
                continue
            bad.append(("no-sums-entry", n)); continue
        h = hashlib.sha256()
        with zf.open(n) as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != want:
            bad.append(("hash", n))
        checked += 1
    for n in sums:
        if n not in names:
            missing.append(n)
    print("verify-zip: files=%d sums=%d checked=%d missing=%d bad=%d" % (
        len([n for n in names if not n.endswith("/")]), len(sums), checked, len(missing), len(bad)))
    for tag, n in bad[:20]:
        print("  ", tag, n)
    for n in missing[:20]:
        print("   missing", n)
    if extract_to:
        print("extracted to", extract_to)
    return 0 if not bad and not missing else 1


def verify_tree(root):
    sp = os.path.join(root, "SHA256SUMS.txt")
    if not os.path.isfile(sp):
        print("FAIL: �Ҳ��� %s" % sp); return 1
    sums = parse_sums(open(sp, encoding="utf-8").read())
    have = set()
    for dp, _dn, fn in os.walk(root):
        for f in fn:
            rel = os.path.relpath(os.path.join(dp, f), root).replace("\\", "/")
            if rel == "SHA256SUMS.txt":
                continue
            have.add(rel)
    bad = []; missing = []
    for rel, want in sums.items():
        p = os.path.join(root, *rel.split("/"))
        if not os.path.isfile(p):
            missing.append(rel); continue
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        if h.hexdigest() != want:
            bad.append(rel)
    extra = sorted(have - set(sums) - {"README.md", "PACK_INFO.json", "verify_assetpack.py"})
    print("verify-tree: sums=%d have=%d missing=%d bad=%d extra=%d" % (
        len(sums), len(have), len(missing), len(bad), len(extra)))
    for x in missing[:20]: print("   missing", x)
    for x in bad[:20]: print("   hash", x)
    for x in extra[:20]: print("   extra", x)
    return 0 if not missing and not bad and not extra else 1


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__); return 2
    target = args[0]
    extract_to = None
    if "--extract" in args:
        extract_to = args[args.index("--extract") + 1]
    if os.path.isdir(target):
        return verify_tree(target)
    rc = verify_zip(target, extract_to)
    if extract_to and rc == 0:
        rc = verify_tree(extract_to)
    return rc


if __name__ == "__main__":
    sys.exit(main())

