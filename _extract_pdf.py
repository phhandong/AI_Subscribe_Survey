import fitz
from pathlib import Path
root=Path(r'C:\Users\THINKPAD\Documents\AI_Subscribe_Survey')
pdf=next(root.glob('*汇报版.pdf'))
out=[]
doc=fitz.open(pdf)
out.append(f'PDF={pdf.name}')
out.append(f'PAGES={doc.page_count}')
img_dir=root/'_pdf_assets'
img_dir.mkdir(exist_ok=True)
for i,page in enumerate(doc, start=1):
    out.append('')
    out.append(f'=== PAGE {i} ===')
    text=page.get_text('text').strip()
    out.append(text)
    images=page.get_images(full=True)
    out.append(f'[IMAGES {len(images)}]')
    # render page preview
    pix=page.get_pixmap(matrix=fitz.Matrix(1.5,1.5), alpha=False)
    pix.save(img_dir/f'page_{i:02d}.png')
    for j,img in enumerate(images, start=1):
        xref=img[0]
        try:
            pix=fitz.Pixmap(doc, xref)
            if pix.n - pix.alpha > 3:
                pix=fitz.Pixmap(fitz.csRGB, pix)
            ext='png'
            p=img_dir/f'p{i:02d}_img{j:02d}.{ext}'
            pix.save(p)
            out.append(f'image {j}: {p.name} {pix.width}x{pix.height}')
            pix=None
        except Exception as e:
            out.append(f'image {j}: ERROR {e}')
(root/'_pdf_extract.txt').write_text('\n'.join(out), encoding='utf-8')
