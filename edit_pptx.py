import sys

try:
    from pptx import Presentation
except ImportError:
    print("python-pptx not found")
    sys.exit(1)

pptx_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review.pptx"
output_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review_Updated.pptx"

try:
    prs = Presentation(pptx_path)
except Exception as e:
    print(f"Error loading presentation: {e}")
    sys.exit(1)

replacements = {
    # Slide 1: Objective
    "Babies usually cry for several reasons such as hunger, pain, discomfort, sleepiness and sickness, but parents often find it difficult to accurately identify the exact need, especially without experience.":
    "To identify the underlying reasons for infant crying, such as hunger, pain, or discomfort, which parents often struggle to recognize without prior experience.",
    
    "To analyze baby crying sounds using advanced audio signal processing techniques like MFCCs, spectrograms, and noise filtering, enabling the extraction of meaningful patterns from the audio.":
    "To analyze crying sounds using robust audio processing techniques, including MFCCs, spectrograms, and noise filtering, for precise pattern extraction.",
    
    "To provide fast and real-time cry classification results through a simple, intuitive, and user-friendly mobile or web interface that allows parents to record or upload the baby’s cry easily.":
    "To deliver real-time cry classification through an intuitive mobile or web interface, allowing parents to effortlessly record or upload audio.",
    
    "To assist parents in understanding their baby’s needs more accurately and quickly, reducing stress, improving decision-making, and enhancing the overall quality of child care.":
    "To assist caregivers in understanding infant needs accurately and rapidly, reducing parental stress and enhancing the overall quality of childcare.",

    # Slide 2: Problem Statement
    "Babies communicate mainly through crying, but different cry types (hunger, pain, discomfort, sleepiness, colic, sickness) often sound very similar to parents, making it extremely challenging to understand the baby’s exact need, especially for new or inexperienced caregivers.":
    "Infants communicate primarily through crying, yet distinct cry types (e.g., hunger, pain, sleepiness) often sound alike, making it difficult for inexperienced caregivers to decipher their exact needs.",
    
    "Incorrect interpretation of baby cries can result in delayed responses, increased parental stress, and situations where the baby’s needs remain unmet, affecting both comfort and health. This creates a strong need for a more reliable and scientific approach.":
    "Misinterpreting a baby's cry can lead to delayed responses and increased parental stress, potentially leaving the infant's needs unmet and impacting their wellbeing.",
    
    "Currently, there is no efficient, accessible, and AI-driven system that can automatically analyze a baby’s cry and provide real-time, accurate feedback to parents about the cause of crying, leaving them dependent solely on guesswork and experience.":
    "Currently, there lacks an accessible, AI-driven system capable of analyzing infant cries to provide real-time, reliable feedback, leaving parents largely dependent on guesswork.",

    # Slide 3: Proposed System
    "The proposed system records or receives the baby’s cry and applies audio preprocessing techniques such as noise removal, MFCC extraction, and spectrogram generation to convert raw audio into meaningful features suitable for analysis.":
    "The system processes recorded infant cries using audio preprocessing techniques—such as noise reduction, MFCC extraction, and spectrogram generation—to convert raw audio into descriptive features.",
    
    "A deep learning-based classification model (CNN/LSTM) is used to analyze these features and accurately identify the baby’s need by categorizing the cry into types such as hunger, pain, discomfort, sleepiness, colic, or sickness.":
    "A deep learning classification model (CNN/LSTM) evaluates these extracted features to accurately categorize the cry into specific needs like hunger, pain, or discomfort.",
    
    "The system provides real-time prediction results through a simple and intuitive mobile or web interface, offering parents instant insights and alerts, helping them respond quickly and confidently to the baby’s needs.":
    "Real-time predictions are delivered through a user-friendly mobile or web interface, providing caregivers with immediate and actionable insights.",
    
    # Slide 4:
    "Block diagram (if applicable)":
    "Block Diagram",
    
    # Slide 5: Hardware & Software Requirements
    "Python 3.9+ with ML libraries such as TensorFlow/PyTorch, Librosa, NumPy, and Scikit-learn for building the AI model.":
    "Software & Libraries: Python 3.9+ with TensorFlow/PyTorch, Librosa, NumPy, and Scikit-learn for AI model development.",
    
    "Development tools such as FastAPI/Flask for backend, Flutter/React for UI, MongoDB/Firebase for storage, and Git/Postman for testing.":
    "Development Tools: FastAPI/Flask (Backend), Flutter/React (UI), MongoDB/Firebase (Database), and Git/Postman (Testing).",
    
    "A good quality microphone or smartphone to record baby cry audio samples for analysis and model training.":
    "Audio Equipment: High-quality microphone or smartphone to record baby cry samples for model training.",
    
    "A computer with minimum i3/i5 processor, 8 GB RAM, and 256–512 GB storage for developing and testing the system.":
    "Hardware Specs: PC with at least an i3/i5 processor, 8GB RAM, and 256GB storage for system development.",

    # Slide 6: Conclusion
    "The AI Cry Analyzer successfully identifies different baby cry types using audio processing and deep learning, helping parents understand their baby's needs more accurately.":
    "The AI Infant Cry Analyser successfully identifies distinct cry types using automated audio processing and deep learning, helping parents comprehend infant needs accurately.",

    "The system provides fast, real-time predictions through a simple user interface, making it practical and easy to use in daily parenting situations.":
    "The system delivers rapid, real-time predictions through an intuitive user interface, rendering it highly practical for daily parenting care.",

    "Overall, the project demonstrates how AI can support childcare by reducing parental stress, improving response time, and enhancing the overall quality of infant care.":
    "Ultimately, this project demonstrates the powerful role of AI in childcare, bridging the communication gap to reduce parental stress and enhance neonatal care.",
    
    # Trying without leading space for Python 3.9+ just in case
    " Python 3.9+ with ML libraries such as TensorFlow/PyTorch, Librosa, NumPy, and Scikit-learn for building the AI model.":
    "Software & Libraries: Python 3.9+ with TensorFlow/PyTorch, Librosa, NumPy, and Scikit-learn for AI model development.",
}

def replace_text_safely(paragraph, new_text):
    if not paragraph.runs:
        return
    # Modify the text of the first run
    first_run = paragraph.runs[0]
    first_run.text = new_text
    
    # Empty out other runs, preserving font structure objects
    for i in range(1, len(paragraph.runs)):
        paragraph.runs[i].text = ""

changes_made = 0

for slide_idx, slide in enumerate(prs.slides):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        for paragraph in shape.text_frame.paragraphs:
            original_text = paragraph.text.strip()
            
            for old_text, new_text in replacements.items():
                if old_text.strip() == original_text:
                    replace_text_safely(paragraph, new_text)
                    print(f"[{slide_idx}] Replaced: '{original_text[:30]}...' -> '{new_text[:30]}...'")
                    changes_made += 1
                    break

# Save file to a NEW name to avoid permission denied if open
try:
    prs.save(output_path)
    print(f"\nSuccessfully saved to {output_path}! Total paragraphs updated: {changes_made}")
except Exception as e:
    print(f"Failed to save presentation: {e}")
