import os
import librosa
import soundfile as sf
import numpy as np
import glob

def preprocess_audio(input_path, output_path, target_sr=None):
    """
    Loads an audio file, trims silence, normalizes volume, and saves it.
    
    Args:
        input_path (str): Path to the raw audio file.
        output_path (str): Path to save the processed audio file.
        target_sr (int, optional): Target sampling rate. Defaults to None (librosa's default if not specified).
    """
    try:
        # 1. Load the audio file
        # sr=None preserves original sampling rate
        y, sr = librosa.load(input_path, sr=target_sr)
        
        # 2. Trim silence from beginning and end
        # top_db=20 is a standard threshold; adjust if needed
        y_trimmed, _ = librosa.effects.trim(y, top_db=20)
        
        # 3. Normalize volume
        # Peak normalization to -1.0 to 1.0 range
        if np.max(np.abs(y_trimmed)) > 0:
            y_normalized = librosa.util.normalize(y_trimmed)
        else:
            y_normalized = y_trimmed
            
        # 4. Create output directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        # 5. Save the cleaned audio file
        sf.write(output_path, y_normalized, sr)
        print(f"Processed: {os.path.basename(input_path)} -> {output_path}")
        
    except Exception as e:
        print(f"Error processing {input_path}: {e}")

def main():
    # Use parent directory for data if running from backend
    data_root = ".." if os.path.basename(os.getcwd()) == "backend" else "."
    raw_data_dir = os.path.join(data_root, "data", "raw")
    processed_data_dir = os.path.join(data_root, "data", "processed")
    
    # Supported audio extensions
    extensions = ("*.wav", "*.mp3", "*.ogg", "*.flac")
    
    # Get all audio files recursively
    audio_files = []
    for ext in extensions:
        audio_files.extend(glob.glob(os.path.join(raw_data_dir, "**", ext), recursive=True))
    
    if not audio_files:
        print(f"No audio files found in {raw_data_dir}")
        return

    print(f"Found {len(audio_files)} audio files to process.")

    for input_file in audio_files:
        # Construct the output path by replacing 'raw' with 'processed'
        # This preserves the subdirectory structure (e.g., data/raw/hungry/ -> data/processed/hungry/)
        relative_path = os.path.relpath(input_file, raw_data_dir)
        output_file = os.path.join(processed_data_dir, relative_path)
        
        preprocess_audio(input_file, output_file)

if __name__ == "__main__":
    main()
