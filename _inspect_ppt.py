from pathlib import Path
from pptx import Presentation
root=Path(r'C:\Users\THINKPAD\Documents\AI_Subscribe_Survey')
for ppt in root.glob('*.pptx'):
    prs=Presentation(str(ppt))
    lines=[f'PPT={ppt.name}', f'SIZE={prs.slide_width}x{prs.slide_height}', f'SLIDES={len(prs.slides)}']
    for idx,slide in enumerate(prs.slides,1):
        lines.append(f'')
        lines.append(f'=== SLIDE {idx} ===')
        for sidx,shape in enumerate(slide.shapes,1):
            txt=''
            if hasattr(shape,'text'):
                txt=shape.text.replace('\n',' | ').strip()
            lines.append(f'{sidx}\t{shape.shape_type}\t{shape.left},{shape.top},{shape.width},{shape.height}\t{txt[:300]}')
    (root/f'_ppt_inspect_{ppt.stem}.txt').write_text('\n'.join(lines),encoding='utf-8')
