# Careless Whisper CLI

A lightweight, always-on CLI tool for local voice-to-text transcription. Records from microphone, transcribes locally with Whisper, and copies to clipboard. No cloud. No data leaves your machine.

## Features

- 🎙️ **Local transcription** - Uses Whisper (via faster-whisper), nothing leaves your machine
- 📋 **Auto-clipboard** - Automatically copies transcription to clipboard
- 🌐 **Multi-language** - Auto-detects language
- ⚡ **Fast** - Uses CTranslate2 for efficient inference
- 🔧 **CLI-first** - Works on Linux servers with audio input

## Installation

### Quick Install

```bash
# Clone or download this repo
cd careless-whisper-cli

# Install dependencies
pip3 install --break-system-packages -r requirements.txt

# Make executable
chmod +x careless-whisper

# Install system-wide (optional)
sudo cp careless-whisper /usr/local/bin/
sudo cp careless_whisper.py /usr/local/bin/
```

### Requirements

- Python 3.8+
- ffmpeg (`apt-get install ffmpeg`)
- PortAudio dev libraries (`apt-get install portaudio19-dev`)
- A microphone

## Usage

### Basic Usage

```bash
# Record until Ctrl+C
careless-whisper

# Record for 10 seconds
careless-whisper --duration 10

# Record for 5 seconds, don't copy to clipboard
careless-whisper -d 5 --no-clipboard
```

### Options

| Flag | Description |
|------|-------------|
| `-m, --model` | Whisper model: tiny, base, small, medium, large-v3 (default: base) |
| `-d, --duration` | Recording duration in seconds (default: record until Ctrl+C) |
| `-l, --list-devices` | List available audio input devices |
| `--no-clipboard` | Don't copy result to clipboard |
| `--download-only` | Just download the model and exit |

### Model Sizes

| Model | Size | Speed | Notes |
|-------|------|-------|-------|
| tiny | ~75 MB | Fastest | Lower accuracy |
| base | ~142 MB | Fast | **Recommended** |
| small | ~466 MB | Moderate | Better accuracy |
| medium | ~1.5 GB | Slow | High accuracy |
| large-v3 | ~3 GB | Slowest | Best accuracy |

## Example

```bash
$ careless-whisper -d 5
🤖 Using Whisper model: base
🎙️  Recording... (press Ctrl+C to stop)
   Or wait 5 seconds...
✅ Recorded 5.0 seconds of audio
🔄 Transcribing...

📝 Transcription (en):
----------------------------------------
Hello, this is a test of the careless whisper CLI
----------------------------------------
✅ Copied to clipboard!

✨ Done!
```

## First Run

On first run, the model will be downloaded automatically (~142 MB for base model). This is a one-time download.

## System-wide Installation

```bash
# Download model
careless-whisper --download-only --model base
```

## License

MIT - Based on [yarivgilad/careless-whisper](https://github.com/YarivGilad/careless-whisper)