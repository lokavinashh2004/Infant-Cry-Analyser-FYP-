import os
import json
import numpy as np
import librosa
import tensorflow as tf
from flask import Flask, request, jsonify
from flask_cors import CORS
import tempfile
from dotenv import load_dotenv
from age_classifier import classify_age_group

# Load environment variables from .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

app = Flask(__name__)
CORS(app)

# Configuration
MODEL_PATH = os.path.join("..", "models", "final_model.h5")
LABEL_MAP_PATH = os.path.join("..", "data", "processed", "features", "label_map.json")

# Load model and label map globally
print("Loading model and label map...")
model = tf.keras.models.load_model(MODEL_PATH)
with open(LABEL_MAP_PATH, "r") as f:
    label_map = json.load(f)
idx_to_class = {v: k for k, v in label_map.items()}

def preprocess_audio(file_path, n_mfcc=40, max_len=128):
    try:
        y, sr = librosa.load(file_path, sr=None)
        y_trimmed, _ = librosa.effects.trim(y, top_db=20)
        
        if np.max(np.abs(y_trimmed)) > 0:
            y_normalized = librosa.util.normalize(y_trimmed)
        else:
            y_normalized = y_trimmed
            
        mfcc = librosa.feature.mfcc(y=y_normalized, sr=sr, n_mfcc=n_mfcc)
        
        if mfcc.shape[1] < max_len:
            pad_width = max_len - mfcc.shape[1]
            mfcc = np.pad(mfcc, pad_width=((0, 0), (0, pad_width)), mode='constant')
        else:
            mfcc = mfcc[:, :max_len]
            
        mfcc = mfcc.T 
        mfcc = np.expand_dims(mfcc, axis=0) 
        
        return mfcc
    except Exception as e:
        print(f"Error preprocessing: {e}")
        return None

@app.route('/predict', methods=['POST'])
def predict_endpoint():
    if 'audio' not in request.files:
        return jsonify({"error": "No audio file provided"}), 400
    
    audio_file = request.files['audio']
    
    # Save to a temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix='.wav') as temp_audio:
        audio_file.save(temp_audio.name)
        temp_path = temp_audio.name

    try:
        # 0. Age Group Classification (Pre-processing step)
        print("Classifying age group...")
        age_result = classify_age_group(temp_path)
        
        # 1. Local Prediction (only if child or unknown)
        local_result = {}
        
        if age_result['age_group'] == 'adult':
            # Skip cry analysis for adults
            local_result = {
                "class": "Not Applicable (Adult Voice Detected)",
                "confidence": 0.0,
                "warning": "This audio appears to be from an adult. Infant cry analysis is designed for children only."
            }
        else:
            # Proceed with infant cry analysis
            features = preprocess_audio(temp_path)
            if features is not None:
                predictions = model.predict(features, verbose=0)
                predicted_idx = np.argmax(predictions[0])
                confidence = float(predictions[0][predicted_idx])
                class_name = idx_to_class.get(predicted_idx, "Unknown")
                
                local_result = {
                    "class": class_name,
                    "confidence": confidence
                }
                
                # Add warning if age classification is uncertain
                if age_result['age_group'] == 'unknown':
                    local_result['warning'] = "Age classification uncertain. Results may be less reliable."
            else:
                local_result = {"error": "Failed to process audio"}

        # 2. Gemini Prediction (optional, only if not adult)
        gemini_result = {}
        if age_result['age_group'] != 'adult':
            try:
                 # Lazy import to avoid circular dependency issues if any
                from compare_models import get_gemini_prediction
                gemini_raw = get_gemini_prediction(temp_path)
                
                # Simple parsing of Gemini output to extract category 
                # (Assuming standard format from our prompt, but keeping raw text as fallback)
                gemini_category = "Unknown"
                if "Category:" in gemini_raw:
                    parts = gemini_raw.split("Category:")
                    if len(parts) > 1:
                        gemini_category = parts[1].split("\n")[0].strip()
                
                gemini_result = {
                    "raw": gemini_raw,
                    "category": gemini_category
                }
            except Exception as e:
                print(f"Gemini Error: {e}")
                gemini_result = {"error": str(e), "category": "Error"}
        else:
            gemini_result = {
                "category": "Not Applicable (Adult Voice)",
                "message": "Gemini analysis skipped for adult vocalizations"
            }

        # 3. Construct Response
        response_data = {
            "age_classification": {
                "age_group": age_result['age_group'],
                "confidence": age_result['confidence'],
                "key_features": {
                    "mean_pitch": age_result.get('features', {}).get('mean_pitch', 0),
                    "median_pitch": age_result.get('features', {}).get('median_pitch', 0),
                    "spectral_centroid": age_result.get('features', {}).get('mean_spectral_centroid', 0)
                }
            },
            "class": local_result.get("class", "Unknown"), # Keep top-level for backward compatibility
            "confidence": local_result.get("confidence", 0.0),
            "local_model": local_result,
            "gemini_model": gemini_result
        }
        
        # Add warning to top level if present
        if 'warning' in local_result:
            response_data['warning'] = local_result['warning']
        
        return jsonify(response_data)

    finally:
        if os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except:
                pass

@app.route('/chat', methods=['POST'])
def chat_endpoint():
    """Baby-care chatbot powered by Gemini — presented as a helpful assistant, not as a raw AI API."""
    data = request.get_json()
    if not data or 'message' not in data:
        return jsonify({"error": "No message provided"}), 400

    user_message = data['message'].strip()
    cry_context = data.get('cry_result', None)  # Optional cry analysis result for context

    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        return jsonify({"reply": "⚠️ The assistant is not configured yet. Please add your GEMINI_API_KEY to the backend/.env file."}), 200

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)

        # Build a context-aware system prompt
        system_prompt = (
            "You are BabyCare Assistant, a warm and supportive guide for parents of infants. "
            "You specialise in infant care: soothing crying babies, feeding schedules, sleep routines, "
            "common health concerns, and understanding baby cues. "
            "Always be empathetic, calm, and practical. Keep answers concise (3-5 sentences). "
            "If the parent seems distressed, acknowledge their feelings first. "
            "Never diagnose medical conditions — always recommend a doctor for serious concerns. "
            "Do NOT mention Gemini, Google, or AI in your replies — you are simply BabyCare Assistant."
        )

        # If there is a cry analysis result, inject it as context
        context_note = ""
        if cry_context:
            cry_class = cry_context.get('class', 'unknown')
            cry_conf = cry_context.get('confidence', 0)
            context_note = (
                f"\n\nContext: The parent just analysed their baby's cry. "
                f"The result was '{cry_class}' with {cry_conf*100:.0f}% confidence. "
                f"Please tailor your advice to this result if relevant."
            )

        full_prompt = system_prompt + context_note + "\n\nParent's question: " + user_message

        models_to_try = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-flash"]
        reply = None
        errors = []
        
        for model_name in models_to_try:
            try:
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(full_prompt)
                reply = response.text.strip()
                break
            except Exception as e:
                errors.append(f"{model_name}: {str(e)}")
                continue

        if not reply:
            error_details = " | ".join(errors)
            if "API key" in error_details or "API_KEY_INVALID" in error_details or "renew the API key" in error_details:
                reply = "Oops! My brain cannot connect right now because the Gemini API key in `backend/.env` is either invalid or expired. Please generate a new key at Google AI Studio and update the file! 💙"
            else:
                reply = f"System Note: Could not connect to Gemini API. Error details: {error_details}"

        return jsonify({"reply": reply})

    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({"reply": "I'm having trouble right now. Please try again shortly. 💙"}), 200


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "healthy"}), 200

if __name__ == '__main__':
    app.run(debug=True, port=5000, use_reloader=False)
