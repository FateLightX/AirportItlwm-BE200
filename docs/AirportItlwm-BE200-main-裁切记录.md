# AirportItlwm BE200 裁切与验证记录

日期：2026-12-11

## 结论

- 当前使用 `Ersiter/Eric-AirportItlwm` 的 `main` 分支，Commit `f821a0a2d3fea46a0ed015abf73eb571115098c1`。
- 驱动只匹配 Intel BE200：`8086:272B`。
- 只保留 BE200 所需的 GL92 固件，不包含其他 Intel 网卡。
- 当前正式包包含 RSN OUI 修复，不包含关联诊断属性。
- DFX 已实测连接：`WPA3 Personal`、`802.11be`、160MHz、NSS 2。
- `boot-args` 当前为空，不再使用 `-itlwpa2transition`。

ForbiddenItlwm 没有参与构建，也没有参与裁切。它不支持 BE200 的设备表、GL92 固件和 MLD API 92 传输层。

## 当前机器

| 项目 | 值 |
| --- | --- |
| 系统 | macOS 26.7.4（25G429） |
| 平台 | Intel x86_64，OpenCore |
| Wi-Fi | Intel BE200，`8086:272B`，子系统 `8086:02F4` |
| 驱动 | `AirportItlwm 2.4.0_FIX41_20261202` |
| 固件 | `iwlwifi-gl-c0-fm-c0-92.ucode` |
| 固件 API | 92 |
| 当前安全 | WPA3 Personal |
| 当前 PHY | 802.11be，信道 36，160MHz |

## 源码

| 用途 | 来源 | Commit |
| --- | --- | --- |
| 当前裁切与修复 | `Ersiter/Eric-AirportItlwm` `main` | `f821a0a2d3fea46a0ed015abf73eb571115098c1` |
| FIX31 历史对照 | `Ersiter/Eric-AirportItlwm` Tag `FIX31-20261109` | `ff82f3e5647ce3885f5d48417b6356a6a23d2163` |

仓库地址：<https://github.com/Ersiter/Eric-AirportItlwm>

FIX31 只作为历史对照和回滚参考；当前正式包来自 `main`。

## 裁切内容

源码只保留两个 BE200 固件文件：

```text
itlwm/firmware-be200/iwlwifi-gl-c0-fm-c0-92.ucode
itlwm/firmware-be200/iwlwifi-gl-c0-fm-c0-92.pnvm
```

`include/FwBinary.cpp` 只生成两个 `FwDesc` 条目。`AirportItlwm/WCL/Info.plist` 的设备匹配改为：

```text
IOPCIMatch = 0x272B8086
```

构建目标为 `AirportItlwm-Tahoe`，配置为 Release，架构为 x86_64，未签名。

## RSN OUI 根因与修复

FIX41 在 DFX 关联阶段返回 status `1`，原始请求中的 RSN IE 为：

```text
30 1a 01 00 ff ff ff 04 ...
```

正确 OUI 应为 `00 0f ac`，实际被写成了 `ff ff ff`。根因在：

```text
itl80211/openbsd/net80211/ieee80211_output.c
ieee80211_add_rsn_body()
```

原代码把复合字面量地址存进局部指针：

```c
const u_int8_t *oui = wpa ? MICROSOFT_OUI : IEEE80211_OUI;
```

该文件按 C++ 编译，复合字面量数组在表达式结束后失效，局部指针变成悬空指针。编译器已报告 `[-Wdangling]`。

修复为静态 OUI 数组：

```c
static const u_int8_t ieee80211_oui[3] = { 0x00, 0x0f, 0xac };
static const u_int8_t microsoft_oui[3] = { 0x00, 0x50, 0xf2 };
const u_int8_t *oui = wpa ? microsoft_oui : ieee80211_oui;
```

修复后 RSN IE 为：

```text
30 18 01 00 00 0f ac 04 ...
```

这不是 HE/EHT 能力本身不兼容，也没有通过关闭 HE/EHT 绕过。

## 构建

```sh
git clone --depth 1 --branch main https://github.com/Ersiter/Eric-AirportItlwm.git
cd Eric-AirportItlwm

git clone https://github.com/acidanthera/MacKernelSDK.git
git -C MacKernelSDK checkout 3f750085caa17ec3a7880f11c11bf4f48cd6a164
python3 scripts/prepare_tahoe_sdk.py

mkdir -p itlwm/firmware-be200
ln -sf ../firmware/iwlwifi-gl-c0-fm-c0-92.ucode itlwm/firmware-be200/iwlwifi-gl-c0-fm-c0-92.ucode
ln -sf ../firmware/iwlwifi-gl-c0-fm-c0-92.pnvm itlwm/firmware-be200/iwlwifi-gl-c0-fm-c0-92.pnvm

python3 scripts/zlib_compress_fw.py include/FwBinary.cpp itlwm/firmware-be200/
perl -0pi -e 's#itlwm/firmware/#itlwm/firmware-be200/#g' itlwm.xcodeproj/project.pbxproj
plutil -replace 'IOKitPersonalities.itlwm.IOPCIMatch' -string '0x272B8086' AirportItlwm/WCL/Info.plist

# 应用 AirportItlwm-BE200-FIX41-OUI-Fix.patch 后再构建
xcodebuild -project itlwm.xcodeproj -scheme AirportItlwm-Tahoe \
  -configuration Release ARCHS=x86_64 \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO build
```

## 当前产物（Slim 精简版，2026-12-29）

2026-12-29 在 Clean 版基础上进一步精简，只适配本机 BE200（`ItlIwx` HAL）：

| 项目 | Clean 版（2026-12-11） | Slim 版（2026-12-29） |
| --- | --- | --- |
| 二进制大小 | 2,062,416 B | 1,596,056 B（-466,360 B，-22.61%） |
| ZIP 大小 | 1,333,880 B | 1,130,866 B（-203,014 B） |
| 全局导出符号 | 2,163 | 12 |

Slim 版裁切内容：

- `AirportItlwm/IOPCIEDeviceWrapper.cpp`：只保留 `ItlIwx` 匹配与实例化，移除 `ItlIwm`、`ItlIwn` 分支。
- `itlwm.xcodeproj/project.pbxproj`：从 `AirportItlwm-Tahoe`（Debug/Release 共用的 Sources 阶段）移除 `hal_iwm/` 16 个 `.cpp` 和 `ItlIwn.cpp`（共 17 个源文件）。
- 新增 `itlwm/exported_symbols_iwx.txt`（11 个内部类的 `gMetaClass` + `_kmod_info`），并在 Tahoe Debug/Release 配置中设置 `EXPORTED_SYMBOLS_FILE`。
  这样链接器 `DEAD_CODE_STRIPPING` 以这 12 个符号为根做死代码回收，清掉未调用的 `cast`/`blf`/`des`/`rmd160`、旧 `amrr`/`mira` 等遗留代码及多余符号表。
- 保留全部实际使用的 BE200 代码：`ItlIwx`、`ItlIwxMld`（本机固件 `MLD_API_SUPPORT` 位开启，`sc_use_mld_api = true`）、`ItlIwxApi86`，以及 RSN OUI 静态数组修复。
- 未启用 LTO（LTO 版为 1,568,968 B，收益仅多约 27 KB，未采用）。

产物与回滚：

| 项目 | 值 |
| --- | --- |
| Slim ZIP | `../AirportItlwm-BE200-Only-FIX41-OUI-Fix-Slim-20261229.zip` |
| Slim 二进制 SHA-256 | `b841ab916f229d6f3a26cdb7b4a5491016db008cbe0b1186ae00b51fd94ad50a` |
| Slim ZIP SHA-256 | `e1f4fb5d19fa2961e2fcac450073a5b87e7cf06674f001c1912eb99c2aa03d79` |
| 替换前 Clean 二进制备份 | `/Users/x/Documents/Codex/黑苹果/.backups/EFI-AirportItlwm-before-Slim-G-20261229-012628/AirportItlwm` |

### Slim 版构建与验证

```sh
xcodebuild -project itlwm.xcodeproj -scheme AirportItlwm-Tahoe \
  -configuration Release ARCHS=x86_64 \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO build
```

校验项：

- 二进制为 x86_64，`nm -gU` 导出符号恰为 `exported_symbols_iwx.txt` 中的 12 个。
- `__mod_init_func` / `__mod_term_func` 各 8 个指针且全部落在 `__text` 内。
- 内嵌 GL92 `ucode`/`pnvm` zlib 数据与 Clean 版逐字节一致，`Info.plist` 功能键一致。
- `scripts/check_rsn_oui.py` 对模拟关联请求返回 `RSN OUI OK: offset=9 oui=000fac length=20`。

## 历史 Clean 版产物（2026-12-11，归档保留）

| 文件 | 用途 | SHA-256 |
| --- | --- | --- |
| `AirportItlwm-BE200-Only-FIX41-OUI-Fix-Clean-20261211.zip` | 当前正式包 | `aeaacdb058ff12d82b0ee951bca005a5380fcc6835af9aa0bb6f35c093d3b17b` |
| 内核二进制 | 内核本体 | `f14c2274ad8325728c190737b578d1d6ec5301fd9cc95536e8d551fa4aac433e` |
| `AirportItlwm-BE200-FIX41-OUI-Fix.patch` | 最小 OUI 修复 | `878d531d531f335df7ca7a57a233b0dcae7020c8eeedee34593bd739e20cbe47` |
| `check_rsn_oui.py` | RSN OUI 回归检查 | `ab3e4461786ed5de60c51485ad577c2280287f049cf70b707a1654f03c8c9844` |

正式包不包含 `AirportItlwm-Assoc*`、`BssIEs`、`CtrlRsn*` 等诊断属性。

## 实机验证

### 关联与协议

```text
Security     = WPA3 Personal
PHY Mode     = 802.11be
Channel      = 36 (5GHz, 160MHz)
NSS          = 2
RSSI         = -45 dBm
CCA          = 0%
boot-args    = 空
Wi-Fi faults = None
Wi-Fi recoveries = None
```

AP beacon 包含 HE Capability、HE Operation、EHT Capability `108` 和 EHT Operation `106`，没有 Multi-Link IE `107`。因此 `MLO=0` 是 AP 侧能力选择，不是驱动关闭 MLO。

### 连通性

```text
ping 10.0.0.1        : 0% loss
curl --interface en3 : HTTP 200
```

### 吞吐参考

`networkQuality -I en3` 在不同时间测得约 `92-315 Mbps` 下行、`22-41 Mbps` 上行；同一时间以太网为约 `577 Mbps-1.1 Gbps` 下行。测试期间 WAN 本身也在波动，不能把单次结果直接归因于驱动。

RSSI 很好、CCA 0%、无 fault/recovery，说明当前不是弱信号问题。剩余性能优化主要在 AP 无线调度、频宽/信道和 WAN，而不是 RSN 或 HE/EHT 协议。

## 安装与回滚

当前 EFI：

```text
/Volumes/EFI/EFI/OC/Kexts/AirportItlwm.kext
```

`config.plist` 未修改。写入 clean 包前的诊断版备份：

```text
.backups/EFI-BE200-FIX41-OUI-Fix-Diag-20261211-1928
```

回滚时把备份中的 `AirportItlwm.kext` 放回上述路径，然后重启。

如需回退 WPA2/PSK 兼容模式：

```sh
sudo nvram boot-args="-itlwpa2transition"
sudo reboot
```

恢复 WPA3 transition 测试模式：

```sh
sudo nvram -d boot-args
sudo reboot
```

## 回归检查

从 `ioreg` 或日志提取 association request hex 后运行：

```sh
python3 Wi-Fi/check_rsn_oui.py '<association-request-hex>'
```

正常输出：

```text
RSN OUI OK: offset=19 oui=000fac length=26
```

## 已归档的失败/对照方向

以下方向已经验证或排除，不再保留独立测试包：

- HE/EHT off：不是根因，而且违反保留 HE/EHT 的目标。
- HE-only：不是根因。
- WPA3 transition 强制单链路：不是本次 AP 拒绝的根因。
- association v1/v2/v3 诊断：只用于定位 OUI，现已合并到本文档。
- `-itlwpa2transition`：当前不再需要；只在需要回退 WPA2 兼容模式时使用。
