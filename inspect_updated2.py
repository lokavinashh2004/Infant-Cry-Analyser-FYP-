import sys
import io

try:
    from pptx import Presentation
except ImportError:
    print("python-pptx not found")
    sys.exit(1)

pptx_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review_Updated.pptx"

with io.open("out2_utf8.txt", "w", encoding="utf-8") as f:
    try:
        prs = Presentation(pptx_path)
        for i, slide in enumerate(prs.slides):
            f.write(f"\n--- Slide {i} ---\n")
            for j, shape in enumerate(slide.shapes):
                if shape.has_text_frame:
                    text = shape.text.replace('\n', ' | ')
                    f.write(f"  Shape {j} ({shape.name}): {text}\n")
    except Exception as e:
        f.write(f"Error reading presentation: {e}\n")
