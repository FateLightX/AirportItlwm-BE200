# AirportItlwm BE200-only snapshot

This repository is a standalone BE200-only source snapshot based on
`Ersiter/Eric-AirportItlwm` main commit
`f821a0a2d3fea46a0ed015abf73eb571115098c1`.

It is not a GitHub fork. The upstream GPL-2.0 license and notices are retained.

## Included changes

- Ethernet matching is limited to BE200 `8086:272B`.
- Only the GL92 ucode and PNVM firmware files are referenced.
- `ieee80211_add_rsn_body()` uses static OUI storage, fixing the C++
  compound-literal lifetime bug that produced an invalid `ff ff ff` RSN OUI.
- Only the `ItlIwx` HAL is compiled and selected (`ItlIwm`/`ItlIwn` sources are
  excluded from the `AirportItlwm-Tahoe` target), and Tahoe exports only
  `itlwm/exported_symbols_iwx.txt` (12 symbols) so dead-code stripping removes
  unused crypto/rate-control code. Binary size: 1,596,056 B (down from 2,062,416 B).
- `scripts/check_rsn_oui.py` checks the RSN OUI in an association-request hex
  dump.
- Build and verification details are in
  `docs/AirportItlwm-BE200-main-裁切记录.md`.

## Build requirements

- Xcode 26.5
- MacKernelSDK `3f750085caa17ec3a7880f11c11bf4f48cd6a164`
- macOS 26.4+ Tahoe target

The trimmed firmware table and Info.plist are already checked in. To build,
install the pinned MacKernelSDK, run `scripts/prepare_tahoe_sdk.py`, and use
the `AirportItlwm-Tahoe` scheme with `ARCHS=x86_64`.

## Verified state

On the development BE200 system this snapshot connects to a WPA2/WPA3
transition AP as `WPA3 Personal`, reports `802.11be`, 160 MHz, NSS 2, and
passes the RSN OUI regression check.
