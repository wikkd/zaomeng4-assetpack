# -*- coding: utf-8 -*-
"""build_assetpack.py — 造梦西游4 素材包 ZC4-ASSET-20261222-01 构建。

输入: _test/assetdisk_wt/zm4/assets (branch assets/diskopt-modern @7b660001)
输出: _test/assetpack/ZC4-ASSET-20261222-01.zip + .sha256 + .PACK_INFO.json
      包内: README.md / PACK_INFO.json / SHA256SUMS.txt / verify_assetpack.py / zm4/assets/...
"""
import hashlib
import json
import os
import time
import zipfile

PACK_ID = "ZC4-ASSET-20261222-01"
PACK_NO = "01"
DATE = "2026-12-22"
BRANCH = "assets/diskopt-modern"
COMMIT = "7b660001aa9814d90008c34d30eedbb24033f614"
HERE = os.path.dirname(os.path.abspath(__file__))
SRC = r"F:/zaomeng4/_test/assetdisk_wt/zm4/assets"
OUT = os.path.join(HERE, PACK_ID + ".zip")
SHAFILE = OUT + ".sha256"
INFO = os.path.join(HERE, PACK_ID + ".PACK_INFO.json")

README = """# 造梦西游4 素材包 {pid}

- **编号（pack number）**: {pno}（pack id: {pid}）
- 生成日期: {date}
- 来源: 分支 {branch} · commit {commit}
- 内容: zm4/assets/ 全部 **{nfiles:,}** 个文件，**{nmib:,} MiB**（未压缩）

## 这份包里有什么

- atlas 源页 WebP（q90）: 3793 页（map_assets 1824 / monster_sheets 1969）
- EDSR×4 → 回落 50×50 的 icon 重绘: 2637 个（icon/prop, icon/skill, icon/wing）
- 其余 .import / *.json / ui / man / map_dragon / audio 等与分支一致
- 与 {branch} @ {commit} 的 zm4/assets 逐文件 SHA-256 一致

## 收到之后怎么验证

1. 先校验压缩包本体 SHA-256（与 .zip.sha256 文件比对；Windows: certutil -hashfile {zipname} SHA256）。
2. 解压到仓库根目录（压缩包里就是 zm4/assets/... 相对路径，直接覆盖）。
3. 解压后校验内容（逐文件 SHA-256，缺/多/改都会报错）:
   python -I verify_assetpack.py <zip 或解压后的仓库根>
4. 重新导入并检查:
   "$GODOT" --headless --nofocus --path zm4 --import
   python -I tools/asset_build.py check
   期望: check: OK (map symbols=1785, pages=2500, sheets=313, man=415, map_dragon=20, shapes=657)

## 哈希 / 编号

- 压缩包 SHA-256: 见同目录 {pid}.zip.sha256 / .PACK_INFO.json
- SHA256SUMS.txt（包内所有文件）: {sums_sha}
- 文件总数（含 4 个元数据文件）: {ntotal:,}

注: 本包只含素材数据；代码、manifest 等元数据（*.json / *.import）已随源码分支提交。
"""

VERIFY = r'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_assetpack.py — 校验 ZC4-ASSET-20261222-01 素材包/解压结果。

用法:
  python -I verify_assetpack.py <包.zip>               # 校验 zip 内全部文件 SHA-256
  python -I verify_assetpack.py <解压后的仓库根目录>     # 校验磁盘上的 zm4/assets 树
  python -I verify_assetpack.py <包.zip> --extract <目录>  # 先解压再校验

返回 0 = 全部通过；1 = 有缺失/多余/哈希不符。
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
        print("FAIL: zip 内缺 SHA256SUMS.txt")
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
            # 3 个元数据文件不在 SHA256SUMS（其本体由压缩包 SHA-256 覆盖）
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
        print("FAIL: 找不到 %s" % sp); return 1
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
'''


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def main():
    t0 = time.time()
    rels = []
    for dp, _dn, fn in os.walk(SRC):
        for f in fn:
            p = os.path.join(dp, f)
            rels.append(os.path.relpath(p, os.path.dirname(SRC)).replace("\\", "/"))
    rels = sorted(set(rels))
    if rels and not rels[0].startswith("assets/"):
        raise SystemExit("unexpected relpath: " + rels[0])
    rels = ["zm4/" + r for r in rels]
    nfiles = len(rels)
    total = sum(os.path.getsize(os.path.join(SRC, r[len("zm4/assets/"):])) for r in rels)
    sums = []
    for r in rels:
        p = os.path.join(SRC, r[len("zm4/assets/"):])
        sums.append(sha_file(p) + "  " + r + "\n")
    sums_text = "".join(sums)
    sums_sha = sha_bytes(sums_text.encode("utf-8"))
    ntotal = nfiles + 4
    readme = README.format(pid=PACK_ID, pno=PACK_NO, date=DATE, branch=BRANCH, commit=COMMIT,
                           nfiles=nfiles, nmib=round(total / 1048576.0, 1), zipname=os.path.basename(OUT),
                           sums_sha=sums_sha, ntotal=ntotal)
    info = {
        "pack_id": PACK_ID, "pack_number": PACK_NO, "created": DATE,
        "branch": BRANCH, "commit": COMMIT,
        "assets_files": nfiles, "assets_bytes": total, "assets_mib": round(total / 1048576.0, 1),
        "archive_entries": ntotal,
        "sha256sums_sha256": sums_sha,
        "contents": "WebP q90 atlas pages (3793) + EDSR x4 -> 50x50 SR icons (2637) + all other assets",
    }
    print("building", OUT, "files", nfiles, "bytes", total, flush=True)
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED, compresslevel=9, allowZip64=True) as z:
        z.writestr("README.md", readme.encode("utf-8"))
        z.writestr("PACK_INFO.json", (json.dumps(info, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
        z.writestr("SHA256SUMS.txt", sums_text.encode("utf-8"))
        z.writestr("verify_assetpack.py", VERIFY.encode("utf-8"))
        for i, r in enumerate(rels):
            p = os.path.join(SRC, r[len("zm4/assets/"):])
            z.write(p, r)
            if i % 2000 == 0:
                print("  zip", i, len(rels), round(time.time() - t0, 1), flush=True)
    print("zip done", round(time.time() - t0, 1), "sec", os.path.getsize(OUT), flush=True)
    az = sha_file(OUT)
    with open(SHAFILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("%s  %s\n" % (az, os.path.basename(OUT)))
    info["archive"] = {"name": os.path.basename(OUT), "bytes": os.path.getsize(OUT),
                       "sha256": az}
    with open(INFO, "w", encoding="utf-8") as fh:
        json.dump(info, fh, ensure_ascii=False, indent=1); fh.write("\n")
    print("archive_sha256", az)
    print("wrote", SHAFILE, INFO)


if __name__ == "__main__":
    main()
