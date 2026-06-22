import importlib.util
mods=['fitz','pdfplumber','pypdf','PyPDF2','pptx','PIL']
lines=[]
for m in mods:
    spec=importlib.util.find_spec(m)
    lines.append(f'{m}\t{spec.origin if spec else "NOT_FOUND"}')
open(r'C:\Users\THINKPAD\Documents\AI_Subscribe_Survey\_py_libs.txt','w',encoding='utf-8').write('\n'.join(lines))
