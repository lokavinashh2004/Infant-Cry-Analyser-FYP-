"""
Simple demonstration of age classification on a single audio file.
"""

import numpy as np
import soundfile as sf
from age_classifier import classify_age_group

# Create a test infant cry (high pitch ~350 Hz)
print("Creating test infant cry audio...")
sample_rate = 22050
duration = 2.0
t = np.linspace(0, duration, int(sample_rate * duration))

# Infant cry characteristics: high pitch with harmonics
frequency = 350  # Hz - typical infant cry
audio = np.sin(2 * np.pi * frequency * t)
audio += 0.5 * np.sin(2 * np.pi * frequency * 2 * t)
audio += 0.3 * np.sin(2 * np.pi * frequency * 3 * t)
audio += 0.05 * np.random.randn(len(t))
audio = audio / np.max(np.abs(audio))

test_file = "test_infant_cry.wav"
sf.write(test_file, audio, sample_rate)
print(f"Created: {test_file}\n")

# Classify
print("Running age classification...")
result = classify_age_group(test_file)

print("\n" + "="*60)
print("AGE CLASSIFICATION RESULT")
print("="*60)
print(f"Age Group: {result['age_group'].upper()}")
print(f"Confidence: {result['confidence']:.2%}")

if 'features' in result and result['features']:
    features = result['features']
    print("\nAcoustic Features:")
    print(f"  Mean Pitch: {features.get('mean_pitch', 0):.2f} Hz")
    print(f"  Median Pitch: {features.get('median_pitch', 0):.2f} Hz")
    print(f"  Spectral Centroid: {features.get('mean_spectral_centroid', 0):.2f} Hz")
    print(f"  Formant 1: {features.get('formant_1', 0):.2f} Hz")
    print(f"  Formant 2: {features.get('formant_2', 0):.2f} Hz")

if 'scores' in result:
    print("\nClassification Scores:")
    print(f"  Child Score: {result['scores']['child_score']:.2f}")
    print(f"  Adult Score: {result['scores']['adult_score']:.2f}")

print("="*60)
print("\nInterpretation:")
if result['age_group'] == 'child':
    print("✓ This audio is classified as a CHILD vocalization.")
    print("  The system will proceed with infant cry analysis.")
elif result['age_group'] == 'adult':
    print("✗ This audio is classified as an ADULT vocalization.")
    print("  The system will skip infant cry analysis and show a warning.")
else:
    print("? Age classification is uncertain.")
    print("  The system will proceed with cry analysis but flag the uncertainty.")
print("="*60)
