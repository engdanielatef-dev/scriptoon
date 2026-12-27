<p align="center"><img src="packaging/icon.png" width="110" alt=""></p>
<h1 align="center">Scriptoon <sub>v0.1</sub></h1>
<p align="center">Paste a script, pick a style, get a narrated explainer video.<br>It runs on your own computer, with no account and no internet needed.</p>
<p align="center">
<a href="https://github.com/engdanielatef-dev/scriptoon/releases/latest/download/Scriptoon-Windows-Setup.exe"><img src="docs/windows.svg" alt="Download for Windows"></a>
&nbsp;
<a href="https://github.com/engdanielatef-dev/scriptoon/releases/latest/download/Scriptoon-Linux.deb"><img src="docs/linux.svg" alt="Download for Linux"></a>
</p>

<p align="center"><img src="docs/app.png" width="820" alt="The Scriptoon window: the script on the left, styles on the right"></p>

## What it does

- **10 video styles:** dark board, white board, motion graphics, animation, neon, maths, space, glass, magazine and code.
- **13 step-by-step slides:** flows, cycles, graphs, code line by line, worked problems, trees and more.
- **6 English voices**, American and British, at the speed you like.
- **Landscape and portrait**, for YouTube and for Reels or Shorts, with captions.
- **Arabic and English interface.**

<p align="center"><img src="docs/styles.jpg" width="820" alt="The ten video styles"></p>

## Install

**Windows 10 or 11 (64-bit).** Download the `.exe` and open it. Windows may show "Windows protected your PC", because the file is not signed yet: choose **More info**, then **Run anyway**.

**Ubuntu 24.04, Mint 22, Debian 13 or newer.** Download the `.deb`, then:

```bash
sudo apt install ./Scriptoon-Linux.deb
```

The download is large because the voice model is included.

## Make your first video

1. Paste your English script, or drop a text file on the box.
2. Click a style to watch a sample of it, then pick a size and a voice.
3. Press **Preview** to see the scenes, then **Make video**.

Your videos are saved in `Videos/Scriptoon`. The **[full guide](docs/GUIDE.md)** shows how to add titles, lists, code, graphs and questions. **[الدليل بالعربي](docs/GUIDE.ar.md)**

## Good to know

- The voice speaks English only. A line in Arabic becomes a silent side note.
- This is an early version. If something breaks, open an issue and include your script.

## Run from source

On Linux with GTK 4, libadwaita 1.5+, PyGObject, pycairo and ffmpeg installed:

```bash
python3 -m venv env && env/bin/pip install -r requirements.txt
python3 packaging/fetch.py
python3 app.py
```

The installers are built by [this workflow](.github/workflows/build.yml).

## Licence

[GPL-3.0](LICENSE): free to use, share and change. Parts made by others are listed in [NOTICE.md](NOTICE.md).
