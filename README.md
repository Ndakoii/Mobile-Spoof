# Mobile-Spoof

[![tests](https://github.com/Ndakoii/Mobile-Spoof/actions/workflows/tests.yml/badge.svg)](https://github.com/Ndakoii/Mobile-Spoof/actions/workflows/tests.yml)

*English · [Tiếng Việt](#mobile-spoof-tiếng-việt)*

An anti-spoofing test lab for Android. It reproduces **location-spoofing and device-tampering techniques** on an Android emulator, collects the signals a detection SDK would inspect over ADB, and compares a clean run with a spoofed run, the way a QA engineer verifies whether a technique is detected.

> Run it only on an emulator or a device you own.

## Why

Location-based services (betting, banking, streaming) must know where a user really is. Attackers fake GPS, hide root, or run apps on emulators. This lab answers one question per technique: **does it leave a signal a detector can catch?**

## What it checks

| Indicator | Signal |
| --- | --- |
| `emulator` | `ro.kernel.qemu`, `ro.boot.qemu`, `ro.hardware` (goldfish/ranchu), `sdk` model, `generic` fingerprint |
| `test_keys_build`, `debuggable_build`, `insecure_build` | `ro.build.tags`, `ro.debuggable`, `ro.secure` |
| `su_binary` | `su` in common paths, `which su` |
| `developer_options`, `usb_debugging` | `development_settings_enabled`, `adb_enabled` |
| `mock_location_app` | app selected as mock-location provider |
| `mock_location_fix` | a fix in `dumpsys location` flagged as mock |

## Project layout

```
spoof_lab/
  adb.py        thin wrapper around the adb CLI
  signals.py    collect raw signals and turn them into indicators
  location.py   GPS fix via the emulator console, dumpsys location parsing
  evidence.py   run a case and save its evidence
  compare.py    diff two runs, Markdown report
  cli.py        python -m spoof_lab
tests/          pytest suite with a fake adb (no device needed)
docs/           test cases and findings
evidence/       run output (git-ignored)
```

## Setup (Windows)

1. Install **Android Studio**, open *Device Manager* and create a virtual device: **Pixel 7, API 34, "Google APIs" image**.
2. Add platform-tools to PATH: `%LOCALAPPDATA%\Android\Sdk\platform-tools`.
3. Start the emulator and check that `adb devices` lists `emulator-5554  device`.
4. Python 3.10+, then `pip install -r requirements-dev.txt`.

## Usage

```powershell
python -m spoof_lab devices
python -m spoof_lab signals
python -m spoof_lab run --case clean --lat 10.7769 --lon 106.7009
python -m spoof_lab run --case spoof_sg --lat 1.3521 --lon 103.8198
python -m spoof_lab diff --a clean --b spoof_sg
```

`run` writes `signals.json`, `dumpsys_location.txt`, `screenshot.png` and `logcat.txt` into `evidence/<case>/<timestamp>/`. `diff` writes `evidence/diff_<a>_vs_<b>.md`.

## Tests

```powershell
python -m pytest
```

The suite uses a fake adb, so it runs anywhere, including CI. Behaviour on a real emulator (the exact `dumpsys location` format and when the mock flag appears) is recorded in [docs/test-cases.md](docs/test-cases.md).

## Test cases

See [docs/test-cases.md](docs/test-cases.md).

---

# Mobile-Spoof (Tiếng Việt)

Phòng lab kiểm thử chống giả mạo (anti-spoofing) trên Android. Công cụ tái hiện các **kỹ thuật giả vị trí và can thiệp thiết bị** trên máy ảo Android, thu thập qua ADB những dấu hiệu mà một SDK phát hiện gian lận sẽ kiểm tra, rồi so sánh lần chạy sạch với lần chạy đã giả mạo. Đây là cách một kỹ sư QA kiểm chứng xem một kỹ thuật có bị phát hiện hay không.

> Chỉ chạy trên máy ảo hoặc thiết bị của chính bạn.

## Vì sao

Các dịch vụ dựa trên vị trí (cá cược, ngân hàng, streaming) cần biết người dùng thật sự đang ở đâu. Kẻ gian thường giả GPS, che giấu root hoặc chạy app trên máy ảo. Với mỗi kỹ thuật, lab này trả lời một câu hỏi: **kỹ thuật đó có để lại dấu hiệu mà bộ phát hiện bắt được không?**

## Những gì được kiểm tra

| Chỉ báo | Dấu hiệu |
| --- | --- |
| `emulator` | `ro.kernel.qemu`, `ro.boot.qemu`, `ro.hardware` (goldfish/ranchu), model chứa `sdk`, fingerprint bắt đầu bằng `generic` |
| `test_keys_build`, `debuggable_build`, `insecure_build` | `ro.build.tags`, `ro.debuggable`, `ro.secure` |
| `su_binary` | file `su` ở các đường dẫn thường gặp, lệnh `which su` |
| `developer_options`, `usb_debugging` | `development_settings_enabled`, `adb_enabled` |
| `mock_location_app` | app được chọn làm nguồn vị trí giả |
| `mock_location_fix` | vị trí trong `dumpsys location` bị gắn cờ mock |

## Cấu trúc project

```
spoof_lab/
  adb.py        lớp bao mỏng quanh lệnh adb
  signals.py    thu thập dấu hiệu thô và chuyển thành chỉ báo
  location.py   đặt GPS qua emulator console, đọc dumpsys location
  evidence.py   chạy một test case và lưu bằng chứng
  compare.py    so sánh hai lần chạy, xuất báo cáo Markdown
  cli.py        python -m spoof_lab
tests/          bộ test pytest dùng adb giả lập (không cần thiết bị)
docs/           test case và kết quả
evidence/       kết quả các lần chạy (không đưa lên git)
```

## Cài đặt (Windows)

1. Cài **Android Studio**, mở *Device Manager* và tạo máy ảo: **Pixel 7, API 34, image "Google APIs"**.
2. Thêm platform-tools vào PATH: `%LOCALAPPDATA%\Android\Sdk\platform-tools`.
3. Bật máy ảo và kiểm tra `adb devices` có dòng `emulator-5554  device`.
4. Python 3.10 trở lên, sau đó chạy `pip install -r requirements-dev.txt`.

## Cách dùng

```powershell
python -m spoof_lab devices
python -m spoof_lab signals
python -m spoof_lab run --case clean --lat 10.7769 --lon 106.7009
python -m spoof_lab run --case spoof_sg --lat 1.3521 --lon 103.8198
python -m spoof_lab diff --a clean --b spoof_sg
```

`run` ghi `signals.json`, `dumpsys_location.txt`, `screenshot.png` và `logcat.txt` vào `evidence/<case>/<thời điểm>/`. `diff` ghi báo cáo ra `evidence/diff_<a>_vs_<b>.md`.

## Kiểm thử

```powershell
python -m pytest
```

Bộ test dùng adb giả lập nên chạy được ở mọi nơi, kể cả trên CI. Hành vi trên máy ảo thật (định dạng chính xác của `dumpsys location` và khi nào cờ mock xuất hiện) được ghi lại trong [docs/test-cases.md](docs/test-cases.md).

## Test case

Xem [docs/test-cases.md](docs/test-cases.md).
