import os
import sys
import json
import numpy as np
import librosa
import soundfile as sf
import tensorflow as tf

def preprocess_audio(file_path, n_mfcc=40, max_len=128):
    """
    Loads, cleans, and extracts MFCC features from a single audio file.
    """
    try:
        # Load audio
        y, sr = librosa.load(file_path, sr=None)
        
        # Trim silence
        y_trimmed, _ = librosa.effects.trim(y, top_db=20)
        
        # Normalize volume
        if np.max(np.abs(y_trimmed)) > 0:
            y_normalized = librosa.util.normalize(y_trimmed)
        else:
            y_normalized = y_trimmed
            
        # Extract MFCCs
        mfcc = librosa.feature.mfcc(y=y_normalized, sr=sr, n_mfcc=n_mfcc)
        
        # Padding or truncating to max_len
        if mfcc.shape[1] < max_len:
            pad_width = max_len - mfcc.shape[1]
            mfcc = np.pad(mfcc, pad_width=((0, 0), (0, pad_width)), mode='constant')
        else:
            mfcc = mfcc[:, :max_len]
            
        # Reshape for Conv1D: (1, time_frames, n_mfcc)
        mfcc = mfcc.T # (time_frames, n_mfcc)
        mfcc = np.expand_dims(mfcc, axis=0) # (1, time_frames, n_mfcc)
        
        return mfcc
        
    except Exception as e:
        print(f"Error preprocessing {file_path}: {e}")
        return None

def predict(audio_path, model_path, label_map_path):
    """
    Predicts the cry class for a given audio file.
    """
    # 1. Load label map
    if not os.path.exists(label_map_path):
        print(f"Error: Label map not found at {label_map_path}")
        return
        
    with open(label_map_path, "r") as f:
        label_map = json.load(f)
    
    # Invert label map to get index-to-class mapping
    idx_to_class = {v: k for k, v in label_map.items()}
    
    # 2. Load model
    if not os.path.exists(model_path):
        print(f"Error: Model not found at {model_path}")
        return
    
    print("Loading model...")
    model = tf.keras.models.load_model(model_path)
    
    # 3. Preprocess audio
    print(f"Analyzing audio: {audio_path}")
    features = preprocess_audio(audio_path)
    
    if features is not None:
        # 4. Run prediction
        predictions = model.predict(features, verbose=0)
        predicted_idx = np.argmax(predictions[0])
        confidence = predictions[0][predicted_idx]
        
        class_name = idx_to_class.get(predicted_idx, "Unknown")
        
        print("\n" + "="*30)
        print(f"Prediction: {class_name}")
        print(f"Confidence: {confidence:.2%}")
        print("="*30)
        
        return class_name, confidence
    else:
        print("Failed to process audio for prediction.")
        return None, 0.0

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python backend/predict.py <path_to_audio_file>")
    else:
        audio_file = sys.argv[1]
        model_file = os.path.join("models", "final_model.h5")
        label_map_file = os.path.join("data", "processed", "features", "label_map.json")
        
        predict(audio_file, model_file, label_map_file)
