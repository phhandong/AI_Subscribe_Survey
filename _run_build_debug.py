try:
    import runpy, traceback
    runpy.run_path(r'C:\Users\THINKPAD\Documents\AI_Subscribe_Survey\_build_codex_ppt.py', run_name='__main__')
except Exception:
    import traceback
    open(r'C:\Users\THINKPAD\Documents\AI_Subscribe_Survey\_build_codex_ppt_error.txt','w',encoding='utf-8').write(traceback.format_exc())
    raise
