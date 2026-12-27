<p align="center"><img src="docs/logo.png" width="150" alt="Scriptoon logo"></p>
<h1 align="center">Scriptoon</h1>
<p align="center">Write a script. Get an explainer video, with drawings, captions and a voice.</p>

<p align="center">
<a href="https://github.com/engdanielatef-dev/scriptoon/releases/latest/download/Scriptoon-Windows-Setup.exe"><img src="docs/get-windows.svg" alt="Download for Windows"></a>
&nbsp;
<a href="https://github.com/engdanielatef-dev/scriptoon/releases/latest/download/Scriptoon-Linux.deb"><img src="docs/get-linux.svg" alt="Download for Linux"></a>
</p>
<p align="center"><sub>Version 0.1 · Free and open source · About 450 MB, because the voice is included</sub></p>

<p align="center"><img src="docs/styles.gif" width="720" alt="The same script in ten different styles"></p>

Paste your text and Scriptoon splits it into scenes, picks the drawings and reads it aloud. The clip above is one script in all ten styles. Everything happens on your computer, so there is no account to make and nothing gets uploaded.

## How it works

<p align="center"><img src="docs/main-window.png" width="800" alt="The main window, with the script on the left and the styles on the right"></p>

1. Paste a script, or drop a text file into the box.
2. Click a style to watch a sample of it, then choose a size and a voice.
3. Press **Make video**. It lands in `Videos/Scriptoon`.

Plain text works. When you want a graph, a flow chart, a table or code explained line by line, the [guide](docs/GUIDE.md) shows what to type.

## Install

**Windows 10 and 11.** Run the installer. Windows will probably warn you that it doesn't recognise the app, because I haven't signed it. Click **More info**, then **Run anyway**.

**Ubuntu 24.04, Mint 22, Debian 13 and newer.** Download the `.deb` and run:

```bash
sudo apt install ./Scriptoon-Linux.deb
```

## Before you start

- The voices speak English only. There are six, American and British.
- Long scripts take a while. A graphics card from NVIDIA helps, but you don't need one.
- This is version 0.1, so expect a few rough edges. If a video comes out wrong, [open an issue](https://github.com/engdanielatef-dev/scriptoon/issues) and paste the script that caused it.

## Run it from source

You need Linux with GTK 4, libadwaita 1.5 or newer, PyGObject, pycairo and ffmpeg.

```bash
python3 -m venv env && env/bin/pip install -r requirements.txt
python3 packaging/fetch.py
python3 app.py
```

## Licence

[GPL-3.0](LICENSE). The voice model, fonts and libraries come from other projects, listed in [NOTICE.md](NOTICE.md).
