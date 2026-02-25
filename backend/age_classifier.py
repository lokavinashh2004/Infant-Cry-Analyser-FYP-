import numpy as np
import librosa

def classify_age_group(file_path):
    """
    Classifies whether the audio is from a child or an adult based on acoustic features.
    
    Key differentiators:
    - Fundamental frequency (pitch): Children have higher pitch (200-400 Hz) vs adults (85-255 Hz)
    - Formant frequencies: Children have higher formant frequencies due to smaller vocal tract
    - Spectral centroid: Children typically have higher spectral centroid
    - Zero crossing rate: Can indicate voice characteristics
    
    Args:
        file_path (str): Path to the audio file
        
    Returns:
        dict: {
            "age_group": "child" or "adult",
            "confidence": float (0-1),
            "features": dict with detailed acoustic measurements
        }
    """
    try:
        # Load audio
        y, sr = librosa.load(file_path, sr=None)
        
        # Trim silence
        y_trimmed, _ = librosa.effects.trim(y, top_db=20)
        
        if len(y_trimmed) == 0:
            return {
                "age_group": "unknown",
                "confidence": 0.0,
                "features": {},
                "error": "Audio too short or silent"
            }
        
        # Extract acoustic features
        features = extract_age_features(y_trimmed, sr)
        
        # Classification logic based on acoustic features
        classification = classify_from_features(features)
        
        return classification
        
    except Exception as e:
        return {
            "age_group": "unknown",
            "confidence": 0.0,
            "features": {},
            "error": str(e)
        }

def extract_age_features(y, sr):
    """
    Extracts acoustic features relevant for age classification.
    
    Args:
        y: Audio time series
        sr: Sample rate
        
    Returns:
        dict: Dictionary of acoustic features
    """
    features = {}
    
    # 1. Fundamental Frequency (F0) - Pitch
    # Using piptrack for pitch detection
    pitches, magnitudes = librosa.piptrack(y=y, sr=sr, fmin=50, fmax=500)
    
    # Extract pitch values where magnitude is significant
    pitch_values = []
    for t in range(pitches.shape[1]):
        index = magnitudes[:, t].argmax()
        pitch = pitches[index, t]
        if pitch > 0:  # Valid pitch
            pitch_values.append(pitch)
    
    if len(pitch_values) > 0:
        features['mean_pitch'] = float(np.mean(pitch_values))
        features['median_pitch'] = float(np.median(pitch_values))
        features['std_pitch'] = float(np.std(pitch_values))
        features['max_pitch'] = float(np.max(pitch_values))
        features['min_pitch'] = float(np.min(pitch_values))
    else:
        # Fallback values
        features['mean_pitch'] = 0.0
        features['median_pitch'] = 0.0
        features['std_pitch'] = 0.0
        features['max_pitch'] = 0.0
        features['min_pitch'] = 0.0
    
    # 2. Spectral Centroid (brightness of sound)
    spectral_centroids = librosa.feature.spectral_centroid(y=y, sr=sr)[0]
    features['mean_spectral_centroid'] = float(np.mean(spectral_centroids))
    features['std_spectral_centroid'] = float(np.std(spectral_centroids))
    
    # 3. Zero Crossing Rate
    zcr = librosa.feature.zero_crossing_rate(y)[0]
    features['mean_zcr'] = float(np.mean(zcr))
    features['std_zcr'] = float(np.std(zcr))
    
    # 4. Spectral Rolloff (frequency below which 85% of spectral energy is contained)
    spectral_rolloff = librosa.feature.spectral_rolloff(y=y, sr=sr, roll_percent=0.85)[0]
    features['mean_spectral_rolloff'] = float(np.mean(spectral_rolloff))
    
    # 5. MFCCs (first few coefficients can indicate vocal tract characteristics)
    mfccs = librosa.feature.mfcc(y=y, sr=sr, n_mfcc=13)
    for i in range(5):  # First 5 MFCCs
        features[f'mfcc_{i}_mean'] = float(np.mean(mfccs[i]))
        features[f'mfcc_{i}_std'] = float(np.std(mfccs[i]))
    
    # 6. Formant-related features (approximated via spectral peaks)
    # Higher formants indicate smaller vocal tract (children)
    spectrum = np.abs(librosa.stft(y))
    freqs = librosa.fft_frequencies(sr=sr)
    
    # Average spectrum
    avg_spectrum = np.mean(spectrum, axis=1)
    
    # Find spectral peaks (approximation of formants)
    from scipy.signal import find_peaks
    peaks, _ = find_peaks(avg_spectrum, height=np.max(avg_spectrum) * 0.1)
    
    if len(peaks) > 0:
        formant_freqs = freqs[peaks[:3]]  # First 3 formants
        features['formant_1'] = float(formant_freqs[0]) if len(formant_freqs) > 0 else 0.0
        features['formant_2'] = float(formant_freqs[1]) if len(formant_freqs) > 1 else 0.0
        features['formant_3'] = float(formant_freqs[2]) if len(formant_freqs) > 2 else 0.0
    else:
        features['formant_1'] = 0.0
        features['formant_2'] = 0.0
        features['formant_3'] = 0.0
    
    return features

def classify_from_features(features):
    """
    Classifies age group based on extracted features using rule-based logic.
    
    Typical ranges:
    - Infant/Child pitch: 250-450 Hz (crying can be even higher)
    - Adult male pitch: 85-180 Hz
    - Adult female pitch: 165-255 Hz
    
    Args:
        features (dict): Extracted acoustic features
        
    Returns:
        dict: Classification result with confidence
    """
    # Initialize scoring
    child_score = 0
    adult_score = 0
    total_checks = 0
    
    # Feature weights (importance)
    weights = {
        'pitch': 3.0,           # Most important
        'spectral': 2.0,        # Important
        'formants': 2.5,        # Very important
        'mfcc': 1.0,            # Supporting
        'zcr': 1.0              # Supporting
    }
    
    # 1. Pitch-based classification (most reliable)
    mean_pitch = features.get('mean_pitch', 0)
    median_pitch = features.get('median_pitch', 0)
    
    if mean_pitch > 0:
        total_checks += weights['pitch']
        
        if mean_pitch > 300:  # Strong indicator of child
            child_score += weights['pitch']
        elif mean_pitch > 220:  # Likely child or high-pitched adult
            child_score += weights['pitch'] * 0.7
            adult_score += weights['pitch'] * 0.3
        elif mean_pitch < 200:  # Likely adult
            adult_score += weights['pitch']
        else:  # Ambiguous range
            child_score += weights['pitch'] * 0.5
            adult_score += weights['pitch'] * 0.5
    
    # 2. Spectral centroid (brightness)
    mean_sc = features.get('mean_spectral_centroid', 0)
    
    if mean_sc > 0:
        total_checks += weights['spectral']
        
        if mean_sc > 3000:  # Higher frequency content (child)
            child_score += weights['spectral']
        elif mean_sc < 2000:  # Lower frequency content (adult)
            adult_score += weights['spectral']
        else:  # Middle range
            child_score += weights['spectral'] * 0.6
            adult_score += weights['spectral'] * 0.4
    
    # 3. Formant frequencies
    f1 = features.get('formant_1', 0)
    f2 = features.get('formant_2', 0)
    
    if f1 > 0 and f2 > 0:
        total_checks += weights['formants']
        
        # Children have higher formants due to smaller vocal tract
        if f1 > 1000 or f2 > 3000:  # High formants
            child_score += weights['formants']
        elif f1 < 700 and f2 < 2000:  # Low formants
            adult_score += weights['formants']
        else:  # Middle range
            child_score += weights['formants'] * 0.5
            adult_score += weights['formants'] * 0.5
    
    # 4. MFCC patterns (supporting evidence)
    mfcc_0_mean = features.get('mfcc_0_mean', 0)
    
    if mfcc_0_mean != 0:
        total_checks += weights['mfcc']
        
        # Higher MFCC values often correlate with higher pitch
        if mfcc_0_mean > 0:
            child_score += weights['mfcc'] * 0.6
            adult_score += weights['mfcc'] * 0.4
        else:
            child_score += weights['mfcc'] * 0.4
            adult_score += weights['mfcc'] * 0.6
    
    # 5. Zero crossing rate
    mean_zcr = features.get('mean_zcr', 0)
    
    if mean_zcr > 0:
        total_checks += weights['zcr']
        
        if mean_zcr > 0.1:  # Higher ZCR (more high-frequency content)
            child_score += weights['zcr'] * 0.6
            adult_score += weights['zcr'] * 0.4
        else:
            child_score += weights['zcr'] * 0.4
            adult_score += weights['zcr'] * 0.6
    
    # Calculate confidence
    if total_checks > 0:
        child_confidence = child_score / total_checks
        adult_confidence = adult_score / total_checks
        
        # Determine classification
        if child_confidence > adult_confidence:
            age_group = "child"
            confidence = child_confidence
        else:
            age_group = "adult"
            confidence = adult_confidence
    else:
        age_group = "unknown"
        confidence = 0.0
    
    return {
        "age_group": age_group,
        "confidence": float(confidence),
        "features": features,
        "scores": {
            "child_score": float(child_score),
            "adult_score": float(adult_score),
            "total_checks": float(total_checks)
        }
    }

# Test function
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python age_classifier.py <path_to_audio_file>")
    else:
        audio_file = sys.argv[1]
        result = classify_age_group(audio_file)
        
        print("\n" + "="*50)
        print("AGE GROUP CLASSIFICATION")
        print("="*50)
        print(f"Age Group: {result['age_group'].upper()}")
        print(f"Confidence: {result['confidence']:.2%}")
        print("\nKey Features:")
        if 'features' in result and result['features']:
            features = result['features']
            print(f"  Mean Pitch: {features.get('mean_pitch', 0):.2f} Hz")
            print(f"  Median Pitch: {features.get('median_pitch', 0):.2f} Hz")
            print(f"  Spectral Centroid: {features.get('mean_spectral_centroid', 0):.2f} Hz")
            print(f"  Formant 1: {features.get('formant_1', 0):.2f} Hz")
            print(f"  Formant 2: {features.get('formant_2', 0):.2f} Hz")
        
        if 'scores' in result:
            print("\nScoring Details:")
            print(f"  Child Score: {result['scores']['child_score']:.2f}")
            print(f"  Adult Score: {result['scores']['adult_score']:.2f}")
        
        if 'error' in result:
            print(f"\nError: {result['error']}")
        
        print("="*50)
