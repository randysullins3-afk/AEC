# WebRTC AEC3 — offline quick start

Target: Windows 10/11 x64, regular CPython 3.14 (64-bit), with pip and VS Code already available. This kit uses pywebrtc-audio 0.2.0, a third-party Python binding to native WebRTC AEC3. It does not require a compiler, GPU, cloud account, or internet during processing.

## 1. Before starting (offline computer)

You do not need internet access. Your friend should have sent you the complete project folder with these files:

- `install_offline.cmd` (updated for Python 3.14)
- `requirements.txt`
- `aec3_demo.py`
- `README.md` (this file)
- `packages/` containing the downloaded Windows x64 Python wheels (`.whl` files)
- Python 3.14 x64 full Windows installer, if Python 3.14 is not already installed
- Optional: Visual C++ x64 redistributable installer, saved documentation, source archives and WAV test recordings.

Do not copy a `.venv` or `.venv314` folder from another computer. A new environment will be created locally.

Open Command Prompt (CMD) and check:

```cmd
py -3.14 --version
py -3.14 -c "import struct; print(struct.calcsize('P')*8)"
py -3.14 -m pip --version
```

Expected: Python 3.14.x, 64, and a pip version associated with Python 3.14. If Python 3.14 is missing, run the supplied full offline Python installer and include pip and the Python launcher. Use standard CPython, not the free-threaded build. You can keep Python 3.15 or any other version installed. Do not use the unqualified `python` command outside the virtual environment.

## 2. Install on the offline computer

Copy the entire folder to the offline computer, e.g. `C:\AEC3-Offline-Starter`. Extract it first if it is a ZIP. Open CMD and run (adjust the path if necessary):

```cmd
cd /d "C:\AEC3-Offline-Starter"
```

Then run:

```cmd
install_offline.cmd
```

This creates an isolated Python environment and installs only from the local wheel folder. Equivalent manual commands:

```cmd
py -3.14 -m venv .venv314
.venv314\Scripts\python.exe -m pip install --no-index --find-links=packages --only-binary=:all: -r requirements.txt
.venv314\Scripts\python.exe -m pip check
.venv314\Scripts\python.exe -c "from pywebrtc_audio import EchoCanceller; EchoCanceller(); print('AEC3 ready')"
```

Expected message: `AEC3 ready`. Do not run `download_packages.cmd` or ordinary online `pip install` commands on the offline computer. The `--no-index --find-links=packages` options install from local wheel files only.

If the optional packages were supplied and you need them, install them locally:

```cmd
.venv314\Scripts\python.exe -m pip install --no-index --find-links=packages --only-binary=:all: scipy soundfile sounddevice matplotlib
```

The basic demo only needs the packages listed in `requirements.txt`. In VS Code open this folder and select `.venv314\Scripts\python.exe` as your Python interpreter if the Python extension is installed. Otherwise run the commands in the integrated CMD terminal; no VS Code extension is required.

## 3. Test without any audio downloads

```cmd
.venv314\Scripts\python.exe aec3_demo.py --self-test
```

The script generates a 12-second synthetic reference and an echo-only microphone signal with a known 80 ms delay. It processes the signals in consecutive 10 ms frames and saves `test_audio/speaker.wav`, `test_audio/mic.wav`, and `test_audio/clean.wav`. It prints the known input delay and late-window echo attenuation (ERLE in dB). The test is synthetic, not a voice-quality benchmark. The printed delay is not a reading from AEC3. No performance score is promised.

## 4. Process actual WAV recordings

Prepare two equal-length mono 16-bit PCM WAV files with matching sample rates (16, 32 or 48 kHz) on the same recording timeline. The reference should be the original signal sent to the speaker, not another recording of the microphone. Preserve the actual acoustic delay between the tracks. Do not manually shift one to remove the delay before testing the internal estimator. For real recordings, preserve timing when resampling or padding trailing silence.

```cmd
.venv314\Scripts\python.exe aec3_demo.py --mic mic.wav --ref speaker.wav --out clean.wav
```

Listen to mic.wav and clean.wav at the same playback volume. If you have a known buffer delay hint, you may pass `--delay-hint-ms 50` (example only). The default is zero, leaving AEC3's internal signal-based delay estimation in operation. The wrapper's stream_delay_ms is a buffer-delay hint, not the internal estimated acoustic delay metric. To read internal AEC3 delay metrics you would need native code or an extended binding. AEC3 does not guarantee perfect echo removal.

## 5. Moving to live calls later

The included program processes WAV files, not system-wide calls. For live use, capture both the speaker reference (e.g. Windows WASAPI loopback) and raw microphone stream, synchronize them, use one persistent EchoCanceller per stream, process 10 ms frames and route the cleaned signal to the calling application (for example via a virtual microphone). Handle hardware clock drift, buffering, clipping and changing delays; disable overlapping AEC where appropriate. The wrapper is not thread-safe. Optional SoundDevice is a starting point for audio device access, not a complete Windows loopback/virtual microphone solution. Ordinary mobile phone calls have additional OS restrictions.

## 6. Troubleshooting

- No matching distribution: check `py -3.14 --version`, 64-bit architecture, and matching wheel tags. Ask the person with internet access to download the compatible Python 3.14 wheels again; do not attempt to build offline.
- DLL load error: install the saved Microsoft Visual C++ x64 redistributable and verify compatible wheels.
- Missing NumPy or engine: rerun the offline installer with the complete `packages` folder. Do not remove --no-index.
- Poor echo reduction: ensure the actual far-end signal is available, timestamps are aligned, clipping is absent, and the engine state persists across frames. Test far-end-only and double-talk separately. ERLE alone cannot establish speech preservation.

## 7. Verification and scope

Run installation and the self-test with networking disabled. If installation fails because a file is missing, ask the person who prepared the kit to supply it. This kit was prepared from the documented Python API and native binding source. The Python syntax was checked, but the actual native package could not be executed in the preparation environment; test results must be obtained on your computer. Exact bundled Google WebRTC revision is not verified. The kit does not contain Microsoft datasets, upstream source archives, or predownloaded Python wheels. Download them as needed using the instructions above.

## Appendix: Instructions for the person preparing the kit (internet required)

Skip this section on the offline computer. On the connected Windows x64 PC, install regular Python 3.14 if needed, open CMD inside the project folder and run:

```cmd
py -3.14 -m pip download --only-binary=:all: --dest packages -r requirements.txt
```

This collects the required wheels and dependencies without installing them. The original `download_packages.cmd` may use the default Python interpreter (e.g. 3.15), so use the explicit command above instead. Copy the complete project folder with `packages/` and the updated installer; exclude `.venv` and `.venv314`.

Download/save these additional resources while connected:

- Engine wheel downloads: https://pypi.org/project/pywebrtc-audio/0.2.0/#files
- NumPy: https://pypi.org/project/numpy/#files
- Wrapper source and examples: https://github.com/strands-labs/pywebrtc-audio/archive/refs/heads/main.zip (main may differ from 0.2.0; prefer a matching release/tag if available)
- Version-specific package documentation: https://pypi.org/project/pywebrtc-audio/0.2.0/
- API guide: https://github.com/strands-labs/pywebrtc-audio/blob/main/README.md
- Original AEC3 code: https://webrtc.googlesource.com/src/+/refs/heads/main/modules/audio_processing/aec3/
- Windows Visual C++ x64 runtime (backup if native DLLs fail to load): https://aka.ms/vc14/vc_redist.x64.exe
- Python 3.14 Windows x64 full installer, only if needed: https://www.python.org/downloads/windows/
- VS Code, only if needed: https://code.visualstudio.com/download
- Microsoft AEC Challenge, for real test pairs: https://github.com/microsoft/AEC-Challenge (download actual WAV files using dataset links or Git LFS, not just pointer files.)
- Optional live audio/analysis packages: https://pypi.org/project/sounddevice/ and https://pypi.org/project/scipy/ (not needed for this demo).

For optional packages, download before disconnecting:

```cmd
py -3.14 -m pip download --only-binary=:all: --dest packages sounddevice scipy soundfile matplotlib
```

They can be installed later using the same `--no-index --find-links=packages` arguments.

