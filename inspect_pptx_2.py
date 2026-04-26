import sys
import io

try:
    from pptx import Presentation
except ImportError:
    print("python-pptx not found")
    sys.exit(1)

pptx_path = r"c:\Users\T.Lok Avinashh\Desktop\Infant-Cry-Analyser-FYP-\Project_Zeroth_Review.pptx"

with io.open("pptx_content.txt", "w", encoding="utf-8") as f:
    try:
        prs = Presentation(pptx_path)
        f.write(f"Total slides: {len(prs.slides)}\n")
        for i, slide in enumerate(prs.slides):
            f.write(f"\n--- Slide {i} ---\n")
            if slide.shapes.title:
                f.write(f"Title Shape Text: {slide.shapes.title.text}\n")
            for j, shape in enumerate(slide.shapes):
                if not shape.has_text_frame:
                    continue
                text = shape.text.replace('\n', ' | ')
                f.write(f"  Shape {j} ({shape.name}): {text}\n")
                
    except Exception as e:
        f.write(f"Error reading presentation: {e}\n")
