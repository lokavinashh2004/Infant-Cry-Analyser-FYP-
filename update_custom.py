import sys

try:
    from pptx import Presentation
except ImportError:
    print("python-pptx not found")
    sys.exit(1)

pptx_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review_Updated.pptx"

try:
    prs = Presentation(pptx_path)
except Exception as e:
    print(f"Error loading presentation: {e}")
    sys.exit(1)

replacements = {
    # Slide 5 (Slide #6)
    "Software & Libraries: Python 3.9+ with TensorFlow/PyTorch, Librosa, NumPy, and Scikit-learn for AI model development.":
    "Software & Libraries: Python 3.9+ with TensorFlow, Librosa, NumPy, and Scikit-learn for model development and audio processing.",
    
    "Development Tools: FastAPI/Flask (Backend), Flutter/React (UI), MongoDB/Firebase (Database), and Git/Postman (Testing).":
    "Development Frameworks: Flask & Python (Backend), React (Frontend Web GUI), Google Gemini API, and Git for version control.",
    
    "Audio Equipment: High-quality microphone or smartphone to record baby cry samples for model training.":
    "Audio Equipment: Microphone or smartphone to capture infant cries, ensuring 1-2 seconds of clear audio for robust analysis.",
    
    "Hardware Specs: PC with at least an i3/i5 processor, 8GB RAM, and 256GB storage for system development.":
    "Hardware Requirements: Computing system with minimum 8GB RAM for real-time acoustic feature extraction and DL inference.",

    # Slide 6 (Slide #7 Conclusion)
    "The AI Infant Cry Analyser successfully identifies distinct cry types using automated audio processing and deep learning, helping parents comprehend infant needs accurately.":
    "The AI Infant Cry Analyser introduces an innovative Age Classification module, accurately filtering out adult voices before utilizing deep learning to classify infant cries.",
    
    "The system delivers rapid, real-time predictions through an intuitive user interface, rendering it highly practical for daily parenting care.":
    "By extracting acoustic metrics (pitch, formants, and MFCCs), the system ensures rapid, high-confidence classifications through an intuitive React-based interface.",
    
    "Ultimately, this project demonstrates the powerful role of AI in childcare, bridging the communication gap to reduce parental stress and enhance neonatal care.":
    "Ultimately, this robust methodology bridges the communication gap between infants and caregivers, preventing false predictions and significantly reducing parental stress."
}

def replace_text_safely(paragraph, new_text):
    if not paragraph.runs:
        return
    first_run = paragraph.runs[0]
    first_run.text = new_text
    
    for i in range(1, len(paragraph.runs)):
        paragraph.runs[i].text = ""

changes_made = 0

for slide in prs.slides:
    for shape in slide.shapes:
        if shape.has_text_frame:
            for paragraph in shape.text_frame.paragraphs:
                original_text = paragraph.text.strip()
                for old_text, new_text in replacements.items():
                    if old_text == original_text:
                        replace_text_safely(paragraph, new_text)
                        changes_made += 1

try:
    prs.save(pptx_path)
    print(f"Successfully updated 'Project_Zeroth_Review_Updated.pptx' directly. Elements matched and updated: {changes_made}")
except PermissionError:
    print("ERROR: Permission Denied. The file is currently open in PowerPoint. Please close it first.")
except Exception as e:
    print(f"Error saving: {e}")
