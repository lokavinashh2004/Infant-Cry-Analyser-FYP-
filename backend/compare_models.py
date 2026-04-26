import os
import sys
import time
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), '.env'))

# Try to import local predict function
# Expecting to be run from the project root or backend directory
try:
    # If running from backend directory directly
    from predict import predict as local_predict
except ImportError:
    try:
        # If running from project root
        from backend.predict import predict as local_predict
    except ImportError:
        print("Error: Could not import 'predict' from backend. Make sure you are in the project root or backend directory.")
        sys.exit(1)

# Configuration
# API key is loaded from .env file (GEMINI_API_KEY=your_key_here)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

def get_gemini_prediction(audio_path):
    """
    Uploads audio to Gemini and gets a classification.
    """
    if not GEMINI_API_KEY:
        return "Error: GEMINI_API_KEY is not set. Please add it to backend/.env"
    
    print(f"   [Gemini] Uploading {os.path.basename(audio_path)}...")
    
    genai.configure(api_key=GEMINI_API_KEY)
    
    try:
        # Upload file
        # Note: 'google.generativeai' handles file uploads for multimodal models
        audio_file = genai.upload_file(path=audio_path)
        
        # Wait for processing if necessary (usually fast for audio)
        while audio_file.state.name == "PROCESSING":
            time.sleep(1)
            audio_file = genai.get_file(audio_file.name)
            
        if audio_file.state.name == "FAILED":
            return "Error: Audio processing failed in Gemini."

        # List of models to try in order of preference
        # Based on available models: models/gemini-2.5-flash, models/gemini-2.0-flash-exp, etc.
        models_to_try = [
            "gemini-2.0-flash-exp",      # Latest experimental flash
            "gemini-2.5-flash",          # even newer?
            "gemini-2.0-flash",
            "gemini-1.5-flash",          # Fallback
            "gemini-1.5-pro",
            "gemini-2.5-pro"
        ]
        
        response = None
        last_error = None
        
        for model_name in models_to_try:
            try:
                print(f"   [Gemini] Trying model: {model_name}...")
                model = genai.GenerativeModel(model_name)
                
                prompt = """
                Analyze this infant cry audio. 
                Classify it into EXACTLY ONE of these categories: 'hungry', 'sleepy', 'pain', 'discomfort', 'belly_pain'.
                
                Output Format:
                Category: <Category Name>
                Reasoning: <Brief explanation>
                """
                
                # Generate content
                response = model.generate_content([prompt, audio_file])
                
                # If we get here, it worked
                return response.text.strip()
                
            except Exception as e:
                error_str = str(e)
                print(f"   [Gemini] Failed with {model_name}: {error_str}")
                
                # Check for network/DNS errors specifically
                if "Unable to find the server" in error_str or "No such host is known" in error_str or "gaierror" in error_str:
                    return f"Network Error: Unable to connect to Gemini API. Please check your internet connection or firewall. (Details: {error_str})"
                
                last_error = e
                # Continue to next model
        
        # If we exhausted all models
        if last_error:
            # check if it was a 404
            if "404" in str(last_error):
                return "Model Error: The specified Gemini models are not available with your API key/Region."
            return f"Gemini Error: {str(last_error)}"
            
        return "Error: Could not generate content with any model."
        
    except Exception as e:
        return f"Gemini Error: {str(e)}"

def main():
    if len(sys.argv) < 2:
        print("Usage: python backend/compare_models.py <path_to_audio_file>")
        return

    audio_path = sys.argv[1]
    
    if not os.path.exists(audio_path):
        print(f"Error: File {audio_path} not found.")
        return

    print("\n" + "="*50)
    print(f"COMPARING MODELS FOR: {os.path.basename(audio_path)}")
    print("="*50 + "\n")

    # --- 1. LOCAL MODEL PREDICTION ---
    print("--- 1. Local Trained Model ---")
    # Paths assumed from project root
    model_path = os.path.join("models", "final_model.h5")
    label_map_path = os.path.join("data", "processed", "features", "label_map.json")
    
    local_class, local_conf = local_predict(audio_path, model_path, label_map_path)
    
    # --- 2. GEMINI PREDICTION ---
    print("\n--- 2. Gemini Model (Flash) ---")
    gemini_result = get_gemini_prediction(audio_path)
    print(f"Result:\n{gemini_result}")

    # --- 3. COMPARISON SUMMARY ---
    print("\n" + "="*50)
    print("COMPARISON SUMMARY")
    print("="*50)
    print(f"Local Model Prediction : {local_class} ({local_conf:.2%})")
    
    # Extract Gemini category for cleaner comparison if possible
    gemini_category = "Unknown"
    for line in gemini_result.split('\n'):
        if "Category:" in line:
            gemini_category = line.split("Category:")[1].strip()
            break
            
    print(f"Gemini Prediction      : {gemini_category}")
    
    match = local_class.lower() in gemini_category.lower() or gemini_category.lower() in local_class.lower()
    print(f"Match                  : {'YES' if match else 'NO'}")
    print("="*50 + "\n")

if __name__ == "__main__":
    main()
