import sys

try:
    from pptx import Presentation
except ImportError:
    print("python-pptx not found")
    sys.exit(1)

pptx_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review_Updated.pptx"

try:
    prs = Presentation(pptx_path)
    for i, slide in enumerate(prs.slides):
        print(f"\n--- Slide {i} ---")
        for j, shape in enumerate(slide.shapes):
            if shape.has_text_frame:
                text = shape.text.replace('\n', ' | ')
                print(f"  Shape {j}: {text[:100]}")
except Exception as e:
    print(f"Error reading presentation: {e}")
