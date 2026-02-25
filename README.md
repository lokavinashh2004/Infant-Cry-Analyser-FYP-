# Infant Cry Analyser - Final Year Project

A full-stack AI-powered application to classify infant cries into categories like hungry, sleepy, pain, etc.

## 🚀 Features
- **Age Classification**: Automatically detects whether audio is from a child or adult before analysis.
- **Modern React Frontend**: Sleek glassmorphism UI with drag-and-drop audio upload.
- **Flask Backend API**: High-performance prediction endpoint using TensorFlow.
- **Automated Pipeline**: Easily retrain the model with new datasets.

---

## 🛠️ Getting Started

### 1. Prerequisites
- Python 3.10+
- Node.js 18+

### 2. Backend Setup
```bash
cd backend
pip install -r requirements.txt
python app.py
```
*The server will run at `http://localhost:5000`.*

### 3. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```
*The UI will be accessible at `http://localhost:5173`.*

---

## 📈 How to Retrain the Model

If you have a new dataset of infant cries, follow these steps:

### 1. Organize your Data
Place your raw audio files (`.wav`, `.mp3`, etc.) in `data/raw/` organized by class folders:
```
data/raw/
├── hungry/
│   ├── sample1.wav
│   └── ...
├── sleepy/
│   ├── sample2.wav
│   └── ...
└── ...
```

### 2. Run the Retraining Pipeline
Run the unified retraining script:
```bash
cd backend
python retrain.py
```
This script will automatically:
1. **Preprocess**: Clean audio (trim silence, normalize volume).
2. **Extract**: Convert audio to MFCC features.
3. **Train**: Train the CNN-LSTM model and save it to `models/final_model.h5`.

---

## 🎯 Age Classification

The system now includes intelligent age classification that automatically determines whether the audio is from a child or an adult **before** performing cry analysis. This ensures accurate results and prevents misclassification of adult vocalizations.

### Key Features:
- **Acoustic Analysis**: Uses pitch, formants, and spectral features to distinguish child from adult voices
- **Smart Filtering**: Skips cry analysis for adult voices and shows appropriate warnings
- **Confidence Scoring**: Provides confidence levels for each classification
- **Visual Feedback**: Color-coded UI indicators (green for child, red for adult)

### Quick Test:
```bash
cd backend
python demo_age_classification.py
```

For detailed information, see [AGE_CLASSIFICATION.md](AGE_CLASSIFICATION.md).

---

## 📂 Project Structure
- `/backend`: Flask API and training scripts.
- `/frontend`: Vite/React application.
- `/data`: Raw and processed audio data + features.
- `/models`: Saved model files.

---

## 👥 Authors
- Developed as a Final Year Project (FYP).
