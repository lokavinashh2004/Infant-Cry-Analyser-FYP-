# Quick Reference: Age Classification

## 🎯 What Does It Do?

The age classifier automatically determines if audio is from a **child** or **adult** before analyzing the cry. This prevents false results from adult voices.

## 🚦 Classification Results

### 👶 CHILD
- **What it means**: Audio is from a child/infant
- **What happens**: System proceeds with cry analysis
- **UI indicator**: Green badge

### 👤 ADULT
- **What it means**: Audio is from an adult
- **What happens**: Cry analysis is skipped
- **UI indicator**: Red badge with warning
- **Message**: "This audio appears to be from an adult. Infant cry analysis is designed for children only."

### ❓ UNKNOWN
- **What it means**: Classification is uncertain
- **What happens**: Cry analysis proceeds with caution flag
- **UI indicator**: Amber warning
- **Message**: "Age classification uncertain. Results may be less reliable."

## 📊 What Features Are Analyzed?

### Displayed in UI:
1. **Mean Pitch**: Average fundamental frequency (Hz)
   - Children: Usually 250-450 Hz
   - Adults: Usually 85-255 Hz

2. **Median Pitch**: Middle value of pitch distribution (Hz)
   - More robust to outliers than mean

3. **Spectral Centroid**: "Brightness" of sound (Hz)
   - Children: Higher values (>3000 Hz)
   - Adults: Lower values (<2000 Hz)

### Used Internally:
- Formant frequencies (vocal tract size)
- Zero crossing rate (frequency content)
- MFCCs (vocal characteristics)
- Spectral rolloff (frequency distribution)

## 💡 Tips for Best Results

### ✅ DO:
- Use clear audio recordings
- Ensure audio is at least 1-2 seconds long
- Minimize background noise
- Use recordings with sustained vocalization

### ❌ DON'T:
- Use very short clips (<0.5 seconds)
- Use heavily compressed audio
- Use recordings with multiple speakers
- Use audio with loud background music

## 🔍 Understanding Confidence Scores

| Confidence | Interpretation |
|------------|----------------|
| 90-100% | Very confident - classification is highly reliable |
| 75-89% | Confident - classification is likely correct |
| 60-74% | Moderate - some uncertainty in classification |
| <60% | Low - classification may be unreliable |

## 📱 Using the Feature

### Via Web UI:
1. Upload your audio file
2. Click "Classify Cry"
3. View age classification card (appears first)
4. Check confidence and features
5. View cry analysis results (if applicable)

### Via API:
```bash
curl -X POST http://localhost:5000/predict \
  -F "audio=@your_audio.wav"
```

Response includes:
```json
{
  "age_classification": {
    "age_group": "child",
    "confidence": 0.85,
    "key_features": { ... }
  },
  ...
}
```

### Via Command Line:
```bash
cd backend
python age_classifier.py path/to/audio.wav
```

## 🐛 Troubleshooting

### Problem: Always classifies as "unknown"
**Possible causes:**
- Audio too short
- Too much background noise
- Audio quality too low

**Solutions:**
- Use longer audio clips (2-3 seconds)
- Record in quieter environment
- Use higher quality recording

### Problem: Incorrect classification
**Possible causes:**
- Edge case (e.g., very high-pitched adult)
- Unusual recording conditions
- Multiple speakers in audio

**Solutions:**
- Check the acoustic features displayed
- Verify audio contains only one speaker
- Try a different audio sample

### Problem: Low confidence scores
**Possible causes:**
- Ambiguous audio characteristics
- Borderline pitch values
- Mixed frequency content

**Solutions:**
- This is normal for some audio
- System will still proceed but flag uncertainty
- Consider recording quality

## 📞 When to Trust the Results

### High Trust Scenarios:
- ✅ Confidence > 80%
- ✅ Clear single speaker
- ✅ Good audio quality
- ✅ Sustained vocalization

### Low Trust Scenarios:
- ⚠️ Confidence < 60%
- ⚠️ Multiple speakers
- ⚠️ Heavy background noise
- ⚠️ Very short audio

## 🎓 Understanding the Science

### Why Pitch Matters:
Children have smaller vocal cords → higher vibration frequency → higher pitch

### Why Formants Matter:
Children have smaller vocal tracts → higher resonance frequencies → higher formants

### Why Spectral Centroid Matters:
Children's voices have more high-frequency energy → "brighter" sound → higher spectral centroid

## 🔗 More Information

- **Detailed Technical Docs**: See `AGE_CLASSIFICATION.md`
- **Implementation Details**: See `IMPLEMENTATION_SUMMARY.md`
- **Source Code**: See `backend/age_classifier.py`

## 📞 Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review the detailed documentation
3. Verify your audio meets quality requirements
4. Check console logs for error messages

---

**Quick Start**: Just upload your audio - the system handles everything automatically! 🚀
