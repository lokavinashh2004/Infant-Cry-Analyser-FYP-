import os
import json
import numpy as np
import librosa
import glob

def extract_mfcc(file_path, n_mfcc=40, max_len=128):
    """
    Extracts MFCC features from an audio file and pads/truncates to a fixed length.
    
    Args:
        file_path (str): Path to the audio file.
        n_mfcc (int): Number of MFCCs to extract.
        max_len (int): Maximum number of time frames for the output feature.
        
    Returns:
        np.ndarray: MFCC features of shape (n_mfcc, max_len).
    """
    try:
        # Load audio file (librosa uses 22050 Hz by default)
        y, sr = librosa.load(file_path, sr=None)
        
        # Extract MFCCs
        mfcc = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=n_mfcc)
        
        # Padding or truncating to max_len
        if mfcc.shape[1] < max_len:
            # Pad with zeros if shorter
            pad_width = max_len - mfcc.shape[1]
            mfcc = np.pad(mfcc, pad_width=((0, 0), (0, pad_width)), mode='constant')
        else:
            # Truncate if longer
            mfcc = mfcc[:, :max_len]
            
        return mfcc
        
    except Exception as e:
        print(f"Error extracting features from {file_path}: {e}")
        return None

def process_data(processed_dir, output_dir, n_mfcc=40, max_len=128):
    """
    Processes all audio files in subfolders, extracts features, and saves them.
    
    Args:
        processed_dir (str): Directory containing cleaned audio files organized by class folders.
        output_dir (str): Directory where features and labels will be saved.
    """
    features = []
    labels = []
    label_map = {}
    
    # Get subdirectories (excluding any feature output dir if it's inside)
    classes = [d for d in os.listdir(processed_dir) if os.path.isdir(os.path.join(processed_dir, d)) and d != 'features']
    classes.sort()
    
    # Create label mapping
    for idx, class_name in enumerate(classes):
        label_map[class_name] = idx
        
    print(f"Detected classes: {classes}")
    
    for class_name in classes:
        class_dir = os.path.join(processed_dir, class_name)
        audio_files = glob.glob(os.path.join(class_dir, "*.wav"))
        
        print(f"Processing {len(audio_files)} files for class: {class_name}")
        
        for audio_file in audio_files:
            mfcc_feat = extract_mfcc(audio_file, n_mfcc=n_mfcc, max_len=max_len)
            if mfcc_feat is not None:
                features.append(mfcc_feat)
                labels.append(label_map[class_name])
                
    # Convert to NumPy arrays
    X = np.array(features)
    y = np.array(labels)
    
    # Create output directory
    os.makedirs(output_dir, exist_ok=True)
    
    # Save features and labels
    np.save(os.path.join(output_dir, "X.npy"), X)
    np.save(os.path.join(output_dir, "y.npy"), y)
    
    # Save label map
    with open(os.path.join(output_dir, "label_map.json"), "w") as f:
        json.dump(label_map, f, indent=4)
        
    print(f"Done! Saved {len(X)} samples.")
    print(f"Features shape: {X.shape}")
    print(f"Labels shape: {y.shape}")
    print(f"Label map saved to {os.path.join(output_dir, 'label_map.json')}")

if __name__ == "__main__":
    # Use parent directory for data if running from backend
    data_root = ".." if os.path.basename(os.getcwd()) == "backend" else "."
    processed_data_dir = os.path.join(data_root, "data", "processed")
    features_output_dir = os.path.join(data_root, "data", "processed", "features")
    
    process_data(processed_data_dir, features_output_dir)
