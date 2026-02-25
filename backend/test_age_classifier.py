"""
Test script to demonstrate age classification functionality.
This script creates synthetic audio samples to test the age classifier.
"""

import numpy as np
import soundfile as sf
import os
from age_classifier import classify_age_group

def create_synthetic_audio(filename, frequency, duration=2.0, sample_rate=22050):
    """
    Creates a synthetic audio file with a specific frequency.
    
    Args:
        filename: Output filename
        frequency: Fundamental frequency in Hz
        duration: Duration in seconds
        sample_rate: Sample rate
    """
    t = np.linspace(0, duration, int(sample_rate * duration))
    
    # Create a more realistic sound with harmonics
    audio = np.sin(2 * np.pi * frequency * t)  # Fundamental
    audio += 0.5 * np.sin(2 * np.pi * frequency * 2 * t)  # 2nd harmonic
    audio += 0.3 * np.sin(2 * np.pi * frequency * 3 * t)  # 3rd harmonic
    
    # Add some noise for realism
    audio += 0.05 * np.random.randn(len(t))
    
    # Normalize
    audio = audio / np.max(np.abs(audio))
    
    # Save
    sf.write(filename, audio, sample_rate)
    print(f"Created: {filename} (Frequency: {frequency} Hz)")

def test_age_classification():
    """
    Test the age classifier with synthetic audio samples.
    """
    print("\n" + "="*60)
    print("AGE CLASSIFICATION TEST")
    print("="*60)
    
    # Create test directory
    test_dir = "test_audio_samples"
    os.makedirs(test_dir, exist_ok=True)
    
    # Test cases: (filename, frequency, expected_classification)
    test_cases = [
        ("infant_cry_high.wav", 400, "child"),      # High pitch - infant
        ("child_voice.wav", 300, "child"),          # Medium-high pitch - child
        ("adult_female.wav", 220, "adult"),         # Adult female range
        ("adult_male.wav", 120, "adult"),           # Adult male range
        ("toddler.wav", 350, "child"),              # Toddler range
    ]
    
    results = []
    
    for filename, frequency, expected in test_cases:
        filepath = os.path.join(test_dir, filename)
        
        # Create synthetic audio
        create_synthetic_audio(filepath, frequency)
        
        # Classify
        result = classify_age_group(filepath)
        
        # Check if classification matches expectation
        is_correct = result['age_group'] == expected
        status = "✓ CORRECT" if is_correct else "✗ INCORRECT"
        
        print(f"\n{'-'*60}")
        print(f"File: {filename}")
        print(f"Frequency: {frequency} Hz")
        print(f"Expected: {expected.upper()}")
        print(f"Classified as: {result['age_group'].upper()}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"Status: {status}")
        
        if 'features' in result and result['features']:
            features = result['features']
            print(f"\nKey Features:")
            print(f"  Mean Pitch: {features.get('mean_pitch', 0):.2f} Hz")
            print(f"  Median Pitch: {features.get('median_pitch', 0):.2f} Hz")
            print(f"  Spectral Centroid: {features.get('mean_spectral_centroid', 0):.2f} Hz")
        
        results.append({
            'filename': filename,
            'expected': expected,
            'classified': result['age_group'],
            'correct': is_correct,
            'confidence': result['confidence']
        })
    
    # Summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    
    correct_count = sum(1 for r in results if r['correct'])
    total_count = len(results)
    accuracy = (correct_count / total_count) * 100 if total_count > 0 else 0
    
    print(f"Total Tests: {total_count}")
    print(f"Correct: {correct_count}")
    print(f"Incorrect: {total_count - correct_count}")
    print(f"Accuracy: {accuracy:.1f}%")
    
    print(f"\n{'='*60}")
    print("Test audio files saved in:", test_dir)
    print(f"{'='*60}\n")

if __name__ == "__main__":
    test_age_classification()
