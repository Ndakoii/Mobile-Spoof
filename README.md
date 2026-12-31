<div align="center">

# 📍 Mobile-Spoof

**Anti-spoofing test lab for Android: reproduce location-spoofing and device-tampering techniques, collect evidence over ADB, and check whether each one leaves a detectable signal.**

[![tests](https://github.com/Ndakoii/Mobile-Spoof/actions/workflows/tests.yml/badge.svg)](https://github.com/Ndakoii/Mobile-Spoof/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Android](https://img.shields.io/badge/Android-API%2034-3DDC84?logo=android&logoColor=white)
![ADB](https://img.shields.io/badge/ADB-platform--tools-34A853?logo=android&logoColor=white)
![pytest](https://img.shields.io/badge/tested%20with-pytest-0A9EDC?logo=pytest&logoColor=white)

**English** · [Tiếng Việt](#-tiếng-việt)

</div>

> [!WARNING]
> Run this lab only on an emulator or a device you own.

## 🎯 Why

Location-based services (betting, banking, streaming) must know where a user really is. Attackers fake GPS, hide root, or run apps on emulators. For each technique this lab answers one question: **does it leave a signal a detector can catch?**

## ⚙️ How it works

```mermaid
flowchart LR
    A["📱 Emulator<br/>clean"] -->|adb| C["🔎 signals<br/>collect + indicators"]
    B["📱 Emulator<br/>spoofed"] -->|adb| C
    C --> D["🗂️ evidence/<br/>signals · dumpsys · screenshot · logcat"]
    D --> E["📊 diff report<br/>what changed?"]
    E --> F{"Outcome"}
    F --> G["✅ detected"]
    F --> H["⚠️ partially detected"]
    F --> I["❌ not detected"]
```

## 🧪 What it checks

| Indicator | Signal |
| --- | --- |
| 🖥️ `emulator` | `ro.kernel.qemu`, `ro.boot.qemu`, `ro.hardware` (goldfish/ranchu), `sdk` model, `generic` fingerprint |
| 🔧 `test_keys_build` · `debuggable_build` · `insecure_build` | `ro.build.tags`, `ro.debuggable`, `ro.secure` |
| 🔓 `su_binary` | `su` in common paths, `which su` |
| 🛠️ `developer_options` · `usb_debugging` | `development_settings_enabled`, `adb_enabled` |
| 📲 `mock_location_app` | app selected as mock-location provider |
| 📍 `mock_location_fix` | a fix in `dumpsys location` flagged as mock |

## 🚀 Quick start

<details open>
<summary><b>Setup (Windows)</b></summary>

1. Install **Android Studio**, open *Device Manager* and create a virtual device: **Pixel 7 · API 34 · "Google APIs" image**.
2. Add platform-tools to PATH: `%LOCALAPPDATA%\Android\Sdk\platform-tools`.
3. Start the emulator and check that `adb devices` lists `emulator-5554  device`.
4. Python 3.10+, then `pip install -r requirements-dev.txt`.

</details>

```powershell
python -m spoof_lab devices                                          # list devices
python -m spoof_lab signals                                          # show indicators
python -m spoof_lab run --case clean    --lat 10.7769 --lon 106.7009 # Ho Chi Minh City
python -m spoof_lab run --case spoof_sg --lat 1.3521  --lon 103.8198 # fake GPS: Singapore
python -m spoof_lab diff --a clean --b spoof_sg                      # compare the two runs
```

`run` writes `signals.json`, `dumpsys_location.txt`, `screenshot.png` and `logcat.txt` into `evidence/<case>/<timestamp>/`.  
`diff` writes `evidence/diff_<a>_vs_<b>.md`.  
`check` compares TC-01 to TC-05 with their expected results and exits with an error on a mismatch; [scripts/run_cases.sh](scripts/run_cases.sh) runs all cases and then this check.

## 🗂️ Project layout

```
spoof_lab/
├── adb.py        thin wrapper around the adb CLI
├── signals.py    collect raw signals and turn them into indicators
├── location.py   GPS fix via the emulator console, dumpsys location parsing
├── evidence.py   run a case and save its evidence
├── compare.py    diff two runs, Markdown report
├── expect.py     expected result of each case, pass/fail check
└── cli.py        python -m spoof_lab
tests/            pytest suite with a fake adb (no device needed)
docs/             test cases and findings
evidence/         run output (git-ignored)
```

## ✅ Tests

```powershell
python -m pytest
```

The suite uses a fake adb, so it runs anywhere, including CI. Behaviour on a real emulator (the exact `dumpsys location` format and when the mock flag appears) is recorded in [docs/test-cases.md](docs/test-cases.md).

## 📋 Test cases

Results on an Android 14 emulator in GitHub Actions:

| ID | Technique | Outcome |
| --- | --- | --- |
| TC-01 | Baseline (clean emulator) | baseline |
| TC-02 | GPS fix via emulator console | ⚠️ partially detected: no mock flag, only emulator indicators |
| TC-03 | Mock location provider | ✅ detected |
| TC-04 | Developer options | ✅ detected (weak signal) |
| TC-05 | Root indicators | ✅ detected (`su` ships with the image) |

### 📸 Evidence

| TC-01 · clean | TC-02 · emulator console | TC-03 · mock provider |
| :---: | :---: | :---: |
| <img src="docs/images/tc01_clean.png" width="240" alt="TC-01: Maps shows Ho Chi Minh City"> | <img src="docs/images/tc02_geofix.png" width="240" alt="TC-02: Maps shows Singapore"> | <img src="docs/images/tc03_mock.png" width="240" alt="TC-03: Maps shows Singapore"> |
| Ho Chi Minh City | Singapore, **no mock flag** | Singapore, **mock flag set** |

TC-02 and TC-03 look the same to the user; only the collected signals tell them apart. Screenshots are cropped from [this run](https://github.com/Ndakoii/Mobile-Spoof/actions/runs/52974445932). Full evidence of the latest run: [`evidence` branch](https://github.com/Ndakoii/Mobile-Spoof/tree/evidence).

Steps, findings and limitations: [docs/test-cases.md](docs/test-cases.md).

---

<div align="center">

# 🇻🇳 Tiếng Việt

</div>

**Phòng lab kiểm thử chống giả mạo (anti-spoofing) trên Android:** tái hiện các kỹ thuật giả vị trí và can thiệp thiết bị, thu thập bằng chứng qua ADB, và kiểm tra xem mỗi kỹ thuật có để lại dấu hiệu bị phát hiện hay không.

> [!WARNING]
> Chỉ chạy trên máy ảo hoặc thiết bị của chính bạn.

## 🎯 Vì sao

Các dịch vụ dựa trên vị trí (cá cược, ngân hàng, streaming) cần biết người dùng thật sự đang ở đâu. Kẻ gian thường giả GPS, che giấu root hoặc chạy app trên máy ảo. Với mỗi kỹ thuật, lab này trả lời một câu hỏi: **kỹ thuật đó có để lại dấu hiệu mà bộ phát hiện bắt được không?**

## ⚙️ Cách hoạt động

Chạy một lần trên máy ảo **sạch** và một lần trên máy ảo **đã giả mạo**. Công cụ thu thập dấu hiệu qua ADB và lưu bằng chứng vào `evidence/`. Sau đó so sánh hai lần chạy để thấy dấu hiệu nào thay đổi, và kết luận: ✅ phát hiện được · ⚠️ phát hiện một phần · ❌ không phát hiện.

## 🧪 Những gì được kiểm tra

| Chỉ báo | Dấu hiệu |
| --- | --- |
| 🖥️ `emulator` | `ro.kernel.qemu`, `ro.boot.qemu`, `ro.hardware` (goldfish/ranchu), model chứa `sdk`, fingerprint bắt đầu bằng `generic` |
| 🔧 `test_keys_build` · `debuggable_build` · `insecure_build` | `ro.build.tags`, `ro.debuggable`, `ro.secure` |
| 🔓 `su_binary` | file `su` ở các đường dẫn thường gặp, lệnh `which su` |
| 🛠️ `developer_options` · `usb_debugging` | `development_settings_enabled`, `adb_enabled` |
| 📲 `mock_location_app` | app được chọn làm nguồn vị trí giả |
| 📍 `mock_location_fix` | vị trí trong `dumpsys location` bị gắn cờ mock |

## 🚀 Bắt đầu nhanh

<details>
<summary><b>Cài đặt (Windows)</b></summary>

1. Cài **Android Studio**, mở *Device Manager* và tạo máy ảo: **Pixel 7 · API 34 · image "Google APIs"**.
2. Thêm platform-tools vào PATH: `%LOCALAPPDATA%\Android\Sdk\platform-tools`.
3. Bật máy ảo và kiểm tra `adb devices` có dòng `emulator-5554  device`.
4. Python 3.10 trở lên, sau đó chạy `pip install -r requirements-dev.txt`.

</details>

```powershell
python -m spoof_lab devices                                          # liệt kê thiết bị
python -m spoof_lab signals                                          # xem các chỉ báo
python -m spoof_lab run --case clean    --lat 10.7769 --lon 106.7009 # TP.HCM
python -m spoof_lab run --case spoof_sg --lat 1.3521  --lon 103.8198 # giả GPS: Singapore
python -m spoof_lab diff --a clean --b spoof_sg                      # so sánh hai lần chạy
```

`run` ghi `signals.json`, `dumpsys_location.txt`, `screenshot.png` và `logcat.txt` vào `evidence/<case>/<thời điểm>/`.  
`diff` ghi báo cáo ra `evidence/diff_<a>_vs_<b>.md`.  
`check` đối chiếu TC-01 đến TC-05 với kết quả mong đợi và báo lỗi nếu sai; [scripts/run_cases.sh](scripts/run_cases.sh) chạy tất cả các case rồi gọi lệnh này.

## 🗂️ Cấu trúc project

```
spoof_lab/
├── adb.py        lớp bao mỏng quanh lệnh adb
├── signals.py    thu thập dấu hiệu thô và chuyển thành chỉ báo
├── location.py   đặt GPS qua emulator console, đọc dumpsys location
├── evidence.py   chạy một test case và lưu bằng chứng
├── compare.py    so sánh hai lần chạy, xuất báo cáo Markdown
├── expect.py     kết quả mong đợi của từng case, kiểm tra pass/fail
└── cli.py        python -m spoof_lab
tests/            bộ test pytest dùng adb giả lập (không cần thiết bị)
docs/             test case và kết quả
evidence/         kết quả các lần chạy (không đưa lên git)
```

## ✅ Kiểm thử

```powershell
python -m pytest
```

Bộ test dùng adb giả lập nên chạy được ở mọi nơi, kể cả trên CI. Hành vi trên máy ảo thật (định dạng chính xác của `dumpsys location` và khi nào cờ mock xuất hiện) được ghi lại trong [docs/test-cases.md](docs/test-cases.md).

## 📋 Test case

Kết quả trên máy ảo Android 14 chạy trong GitHub Actions:

| ID | Kỹ thuật | Kết quả |
| --- | --- | --- |
| TC-01 | Máy ảo sạch | mốc so sánh |
| TC-02 | Đổi GPS qua emulator console | ⚠️ phát hiện một phần: không có cờ mock, chỉ lộ là máy ảo |
| TC-03 | Nguồn vị trí giả (mock provider) | ✅ phát hiện được |
| TC-04 | Developer options | ✅ phát hiện được (dấu hiệu yếu) |
| TC-05 | Dấu hiệu root | ✅ phát hiện được (`su` có sẵn trong image) |

### 📸 Minh chứng

| TC-01 · máy sạch | TC-02 · emulator console | TC-03 · mock provider |
| :---: | :---: | :---: |
| <img src="docs/images/tc01_clean.png" width="240" alt="TC-01: Maps shows Ho Chi Minh City"> | <img src="docs/images/tc02_geofix.png" width="240" alt="TC-02: Maps shows Singapore"> | <img src="docs/images/tc03_mock.png" width="240" alt="TC-03: Maps shows Singapore"> |
| TP.HCM | Singapore, **không có cờ mock** | Singapore, **có cờ mock** |

Nhìn màn hình thì TC-02 và TC-03 giống nhau; chỉ dấu hiệu thu thập được mới phân biệt được hai cách giả. Ảnh được cắt từ [lần chạy này](https://github.com/Ndakoii/Mobile-Spoof/actions/runs/52974445932). Minh chứng đầy đủ của lần chạy mới nhất: [nhánh `evidence`](https://github.com/Ndakoii/Mobile-Spoof/tree/evidence).

Các bước, nhận xét và hạn chế: [docs/test-cases.md](docs/test-cases.md).
