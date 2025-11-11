#!/usr/bin/env python3
from pptx import Presentation
import sys

def extract_text_from_pptx(pptx_path):
    """Extrae todo el texto de un archivo PowerPoint"""
    prs = Presentation(pptx_path)
    
    all_text = []
    
    for slide_num, slide in enumerate(prs.slides, 1):
        slide_text = f"\n{'='*60}\nDIAPOSITIVA {slide_num}\n{'='*60}\n"
        
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                if shape.text.strip():
                    slide_text += shape.text + "\n"
            
            # Extraer texto de tablas
            if shape.has_table:
                table = shape.table
                for row in table.rows:
                    row_text = " | ".join([cell.text for cell in row.cells])
                    slide_text += row_text + "\n"
        
        all_text.append(slide_text)
    
    return "\n".join(all_text)

if __name__ == "__main__":
    pptx_path = "/vercel/sandbox/uploads/LESIONES POR ARMA BLANCA.pptx"
    content = extract_text_from_pptx(pptx_path)
    print(content)
