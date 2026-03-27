#!/usr/bin/env python3
"""
Careless Whisper CLI - Local voice-to-text transcription
Usage: python careless_whisper.py [--model MODEL] [--duration SECONDS]
"""

import argparse
import signal
import sys
import threading
import time
from pathlib import Path

import pyperclip
import sounddevice as sd
from faster_whisper import WhisperModel

# Global for graceful stopping
recording = False
audio_data = []
sample_rate = 16000
channels = 1


def audio_callback(indata, frames, time_info, status):
    """Callback for audio stream - just record audio data"""
    if recording:
        audio_data.append(indata.copy())


def signal_handler(sig, frame):
    """Handle Ctrl+C gracefully"""
    global recording
    print("\n🛑 Stopping recording...")
    recording = False


def list_devices():
    """List available audio input devices"""
    print("\n🎤 Available input devices:")
    try:
        devices = sd.query_devices(kind='input')
        if isinstance(devices, dict):
            if devices['default_input_device'] is not None:
                print(f"  [{devices['default_input_device']}] {devices['name']}")
            else:
                print("  (No input devices found)")
        else:
            found = False
            for dev in devices:
                if dev['max_input_channels'] > 0:
                    print(f"  [{dev['index']}] {dev['name']}")
                    found = True
            if not found:
                print("  (No input devices found)")
    except Exception as e:
        print(f"  (Error querying devices: {e})")


def download_model(model_name: str):
    """Download Whisper model if not present"""
    print(f"📥 Downloading model '{model_name}' (first time only)...")
    print("   This may take a few minutes...")
    
    # Use base model by default - good balance of speed/accuracy
    model_size = model_name if model_name else "base"
    
    try:
        # Download and load the model
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        print("✅ Model ready!")
        return model
    except Exception as e:
        print(f"❌ Error downloading model: {e}")
        sys.exit(1)


def record_audio(duration: int = None):
    """Record audio from microphone"""
    global recording, audio_data
    
    audio_data = []
    recording = True
    
    print(f"🎙️  Recording... (press Ctrl+C to stop)")
    print("   Or wait {} seconds...".format(duration if duration else "indefinitely"))
    
    try:
        with sd.InputStream(
            samplerate=sample_rate,
            channels=channels,
            dtype='float32',
            callback=audio_callback
        ):
            if duration:
                time.sleep(duration)
                recording = False
            else:
                while recording:
                    time.sleep(0.1)
    except Exception as e:
        print(f"❌ Recording error: {e}")
        sys.exit(1)
    
    if not audio_data:
        print("❌ No audio recorded")
        sys.exit(1)
    
    # Combine all audio chunks
    import numpy as np
    audio = np.concatenate(audio_data, axis=0)
    audio = audio.flatten()
    
    # Convert to 16-bit PCM
    audio = (audio * 32767).astype(np.int16)
    
    return audio


def transcribe(model, audio):
    """Transcribe audio using Whisper"""
    print("🔄 Transcribing...")
    
    try:
        segments, info = model.transcribe(
            audio,
            language="auto",  # Auto-detect language
            beam_size=5,
            vad_filter=True,  # Voice activity detection
            vad_parameters=dict(min_silence_duration_ms=500)
        )
        
        # Collect all segments
        text_parts = []
        for segment in segments:
            text_parts.append(segment.text.strip())
        
        full_text = " ".join(text_parts)
        return full_text, info.language
    except Exception as e:
        print(f"❌ Transcription error: {e}")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="Careless Whisper CLI - Local voice-to-text transcription"
    )
    parser.add_argument(
        "--model", "-m",
        default="base",
        choices=["tiny", "base", "small", "medium", "large-v3"],
        help="Whisper model size (default: base)"
    )
    parser.add_argument(
        "--duration", "-d",
        type=int,
        default=None,
        help="Recording duration in seconds (default: record until Ctrl+C)"
    )
    parser.add_argument(
        "--list-devices", "-l",
        action="store_true",
        help="List available audio input devices"
    )
    parser.add_argument(
        "--no-clipboard",
        action="store_true",
        help="Don't copy result to clipboard"
    )
    parser.add_argument(
        "--download-only",
        action="store_true",
        help="Just download the model and exit"
    )
    
    args = parser.parse_args()
    
    # Handle list devices
    if args.list_devices:
        list_devices()
        return
    
    # Setup signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    # Model info
    print(f"🤖 Using Whisper model: {args.model}")
    
    # Download/load model
    model = download_model(args.model)
    
    if args.download_only:
        print("✅ Model downloaded successfully!")
        return
    
    # Record audio
    audio = record_audio(args.duration)
    print(f"✅ Recorded {len(audio) / sample_rate:.1f} seconds of audio")
    
    # Transcribe
    text, language = transcribe(model, audio)
    
    if not text:
        print("❌ No speech detected")
        sys.exit(1)
    
    # Output result
    print(f"\n📝 Transcription ({language}):")
    print("-" * 40)
    print(text)
    print("-" * 40)
    
    # Copy to clipboard
    if not args.no_clipboard:
        pyperclip.copy(text)
        print("✅ Copied to clipboard!")
    
    print("\n✨ Done!")


if __name__ == "__main__":
    main()