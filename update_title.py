import sys
try:
    from pptx import Presentation
except ImportError:
    print("python-pptx not found")
    sys.exit(1)

pptx_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review.pptx"

try:
    prs = Presentation(pptx_path)
    
    # Update title on Slide 0
    slide = prs.slides[0]
    for shape in slide.shapes:
        if shape.has_text_frame and "TENTATIVE TITLE" in shape.text:
            shape.text_frame.text = "Infant Cry Analyser"
            print("Successfully updated the title on Slide 0 to 'Infant Cry Analyser'.")
            
    # Save the modified presentation
    prs.save(pptx_path)
    print("Presentation saved successfully.")
    
except Exception as e:
    print(f"Error updating presentation: {e}")
