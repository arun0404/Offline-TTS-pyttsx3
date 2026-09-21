# VoiceCraft — Offline Indian TTS

VoiceCraft is a modern offline Text-to-Speech (TTS) web application built using FastAPI and pyttsx3. It drives the Windows SAPI voices already installed on your machine, so speech is generated entirely offline — no internet connection or external API calls required.

![Python](https://img.shields.io/badge/python-3.10-blue) ![Platform](https://img.shields.io/badge/platform-Windows-lightgrey) ![FastAPI](https://img.shields.io/badge/backend-FastAPI-009688)

## Features

- Fully offline TTS — nothing leaves your machine
- Indian English male & female voices (Ravi, Heera, and more)
- Audio preview player in the browser
- Download generated audio as WAV
- Adjustable speech speed, normalized so every voice reads at the same words-per-minute
- Adjustable volume control
- FastAPI backend, modern responsive dark UI

## Supported voices

The app automatically detects installed Windows SAPI voices, including:

- Microsoft Ravi (Indian Male)
- Microsoft Heera (Indian Female)
- Microsoft David
- Microsoft Hazel
- Microsoft Zira

Any other voice installed in Windows will also appear automatically.

## Tech stack

**Backend:** Python, FastAPI, pyttsx3, Uvicorn
**Frontend:** HTML, CSS, JavaScript (single embedded page, no build step)

## Prerequisites

- Windows 10/11 (this project depends on the Windows SAPI voice engine via `pyttsx3`/`comtypes`/`pywin32`, so it will not run on macOS/Linux)
- Python 3.10
- PowerShell

## Installation

Dependencies are installed **offline** from the wheel files bundled in [`packages/`](./packages) — no PyPI access is required.

1. **Create a virtual environment:**
   ```powershell
   python -m venv venv
   ```
2. **Activate it:**
   ```powershell
   .\venv\Scripts\activate
   ```
3. **Install the packaging tools first** (required before installing anything else offline):
   ```powershell
   pip install --no-index --find-links=./packages wheel setuptools
   ```
4. **Install the project dependencies:**
   ```powershell
   pip install --no-index --find-links=./packages -r requirements.txt
   ```

## Running the server

```powershell
uvicorn main_server:app --reload
```

Then open **http://127.0.0.1:8000** in your browser.

> Alternatively, run `python main_server.py` directly — this starts the server on port `3600` instead (see the `if __name__ == "__main__"` block in `main_server.py`).

## Enabling additional Indian voices (Heera / Ravi)

If Ravi/Heera aren't showing up, the voice engine files may need to be installed first, and/or their registry entries need to be copied to where `pyttsx3` looks.

1. If you have the `en-IN` voice engine files, place them in:
   ```
   C:\Windows\Speech\Engines\TTS\en-IN\
   ```
2. On some Windows installs, Heera and Ravi are registered under `Speech_OneCore` but not under the classic `Speech` key that `pyttsx3` reads from. **Run PowerShell as Administrator**, then:
   ```powershell
   Get-ChildItem "HKLM:\SOFTWARE\Microsoft\Speech_OneCore\Voices\Tokens" | Where-Object { $_.Name -match "Heera|Ravi" } | ForEach-Object { Copy-Item $_.PSPath -Destination "HKLM:\SOFTWARE\Microsoft\Speech\Voices\Tokens" -Recurse }
   ```
3. Restart the server afterwards — voices are enumerated once at startup.

## Usage

1. Select a voice from the voice grid.
2. Type or paste the text you want spoken (up to 5000 characters).
3. Adjust **Speed** (0–100, normalized to ~150 WPM at the default of 50) and **Volume**.
4. Click **Generate Preview** to synthesize and play the audio in-browser.
5. Click **Download Preview** to save the generated WAV file locally.

## Voice speed calibration

`pyttsx3`'s numeric `rate` property doesn't mean the same words-per-minute across different SAPI voices — at the same rate value, one voice can run noticeably faster or slower than another. VoiceCraft corrects for this with a per-voice calibration multiplier, so the 0–100 speed slider produces a consistent target WPM regardless of which voice is selected.

To check the resolved rate for every voice at a given slider position:

```
GET /calibration_info?speed=50
```

To calibrate a newly added voice, see the step-by-step instructions in the comments above `VOICE_CALIBRATION` in `main_server.py`.

## Project structure

```
main_server.py     FastAPI app, TTS logic, and embedded frontend (single file)
requirements.txt   Pinned dependency versions
packages/           Offline wheel cache used for installation
generated_tts/      Example generated audio output
```

## License

No license specified.
