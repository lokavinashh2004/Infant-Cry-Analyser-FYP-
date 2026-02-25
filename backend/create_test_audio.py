import numpy as np
import soundfile as sf
import os

def create_dummy_wav(filename, duration=2.0, sr=22050, freq=440.0):
    """Creates a dummy WAV file with a sine wave and some silence."""
    t = np.linspace(0, duration, int(sr * duration), endpoint=False)
    # Sine wave
    audio = 0.5 * np.sin(2 * np.pi * freq * t)
    
    # Add 1 second of silence at the beginning and end
    silence = np.zeros(sr)
    audio_with_silence = np.concatenate([silence, audio, silence])
    
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    sf.write(filename, audio_with_silence, sr)
    print(f"Created dummy WAV: {filename}")

if __name__ == "__main__":
    create_dummy_wav("data/raw/test_sample.wav")
