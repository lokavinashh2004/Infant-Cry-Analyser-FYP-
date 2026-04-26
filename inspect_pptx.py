import sys
try:
    from pptx import Presentation
except ImportError:
    print("python-pptx not found. Please install it with 'pip install python-pptx'")
    sys.exit(1)

pptx_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review.pptx"

try:
    prs = Presentation(pptx_path)
    print(f"Total slides: {len(prs.slides)}")
    for i, slide in enumerate(prs.slides):
        print(f"\n--- Slide {i} ---")
        if slide.shapes.title:
            print(f"Title: {slide.shapes.title.text}")
        for j, shape in enumerate(slide.shapes):
            if not shape.has_text_frame:
                continue
            text = shape.text.replace('\n', ' | ')
            print(f"  Shape {j} ({shape.name}): {text[:100]}")
            
except Exception as e:
    print(f"Error reading presentation: {e}")
