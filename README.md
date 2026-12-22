# 造梦西游4 素材包存储（公开）

本仓库存放《造梦西游4》Godot 重制项目的**优化后素材包**，仅本地学习用，不分发。

- 代码仓库（Gitee）：<https://gitee.com/hou-xiangling/zaomeng4>（README 顶部「素材包（其他开发者必读）」有下载说明）
- 素材包对应分支：`assets/diskopt-modern` @ `7b660001`（已并入 Gitee main `dbf46005`）

## 当前素材包

| 项目 | 值 |
|---|---|
| 编号 (pack number) | **01** |
| pack id | `ZC4-ASSET-20261222-01` |
| 来源 | 分支 `assets/diskopt-modern` @ `7b660001aa9814d90008c34d30eedbb24033f614` |
| 下载 | **Releases → `assetpack-01`** → `ZC4-ASSET-20261222-01.zip` |
| 压缩包大小 | 870,294,240 bytes（830.0 MiB） |
| 未压缩 | 903.0 MiB / 21,622 文件（含 4 个元数据 → 压缩包 21,626 条目） |
| 压缩包 SHA-256 | `95ac2ad57080e1fe8d16ad6267bffd4da605eeea4fc2348f590e2ba4feed5309` |
| SHA256SUMS.txt SHA-256 | `b5b6b5cb518f99dce8041e2321079cec7c6718138690ace4ee661fd94d8c66c2` |

内容：atlas 源页 WebP（q90）3793 页（map_assets 1824 / monster_sheets 1969）+ EDSR×4→回落 50×50 的 icon 重绘 2637 个 + 其余 `zm4/assets` 全部文件。

## 接收后校验（必做）

1. 下载 release 里的 `ZC4-ASSET-20261222-01.zip`，先核对本体 SHA-256：
   - PowerShell：`Get-FileHash -Algorithm SHA256 .\ZC4-ASSET-20261222-01.zip`
   - 或 cmd：`certutil -hashfile ZC4-ASSET-20261222-01.zip SHA256`
   - 结果应为 `95ac2ad5...feed5309`（与 `ZC4-ASSET-20261222-01.zip.sha256` 文件一致）
2. 解压到仓库根目录（包内路径为 `zm4/assets/...`）。
3. 逐文件校验：
   `python -I verify_assetpack.py ZC4-ASSET-20261222-01.zip`
   → 期望 `verify-zip: files=21626 sums=21622 checked=21622 missing=0 bad=0`
   或解压后：`python -I verify_assetpack.py <解压目录>`
   → 期望 `verify-tree: sums=21622 have=21625 missing=0 bad=0 extra=0`
4. `godot --headless --path zm4 --import`，然后 `python -I tools/asset_build.py check`
   → 期望 `check: OK (map symbols=1785, pages=2500, sheets=313, man=415, map_dragon=20, shapes=657)`

## 仓库文件

- `ZC4-ASSET-20261222-01.zip.sha256` — 压缩包 SHA-256 文件（标准 sha256sum 格式）
- `ZC4-ASSET-20261222-01.PACK_INFO.json` — 编号 / commit / 文件数 / 大小 / 哈希
- `ZC4-ASSET-20261222-01.VERIFY.txt` — 校验卡（含实测结果）
- `SHA256SUMS.txt` — 21622 个素材文件逐文件 SHA-256（与压缩包内同一份）
- `verify_assetpack.py` — 逐文件校验脚本（zip 或解压目录）
- `build_assetpack.py` — 素材包构建脚本（可复现）
- `ZC4-ASSET-20261222-01.README.md` — 压缩包内的 README
- `ZC4-ASSET-20261222-01.zip` — **在 Releases 里**（830 MiB，不放进 git 历史，避免 GitHub 100MB 单文件限制）
