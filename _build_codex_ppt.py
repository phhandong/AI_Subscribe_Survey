from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_THEME_COLOR
from copy import deepcopy

root = Path(r'C:\Users\THINKPAD\Documents\AI_Subscribe_Survey')
ppt_path = root / 'Codex购买方案_汇报版_按模板生成.pptx'
asset_dir = root / '_pdf_assets'
prs = Presentation(str(ppt_path))
W, H = prs.slide_width, prs.slide_height

# Palette sampled to match the HEU-style template: deep teal/blue, university green, warm gold accent.
NAVY = RGBColor(17, 65, 94)
TEAL = RGBColor(0, 119, 126)
GREEN = RGBColor(30, 132, 73)
GOLD = RGBColor(218, 164, 48)
LIGHT = RGBColor(245, 248, 250)
MID = RGBColor(219, 231, 235)
DARK = RGBColor(28, 43, 52)
GRAY = RGBColor(92, 105, 112)
WHITE = RGBColor(255, 255, 255)
RED = RGBColor(181, 73, 59)

EMU_PER_INCH = 914400

def emu_in(v): return int(v * EMU_PER_INCH)

def set_text(tf, text, size=18, color=DARK, bold=False, font='Microsoft YaHei', align=None):
    tf.clear()
    p = tf.paragraphs[0]
    p.text = text
    p.font.name = font
    p.font.size = Pt(size)
    p.font.bold = bold
    p.font.color.rgb = color
    if align is not None:
        p.alignment = align
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return p

def add_textbox(slide, x, y, w, h, text, size=18, color=DARK, bold=False, align=None):
    shp = slide.shapes.add_textbox(emu_in(x), emu_in(y), emu_in(w), emu_in(h))
    set_text(shp.text_frame, text, size, color, bold, align=align)
    shp.text_frame.margin_left = emu_in(0.05)
    shp.text_frame.margin_right = emu_in(0.05)
    shp.text_frame.margin_top = emu_in(0.02)
    shp.text_frame.margin_bottom = emu_in(0.02)
    return shp

def add_rect(slide, x, y, w, h, fill, line=None, radius=False):
    shape = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape, emu_in(x), emu_in(y), emu_in(w), emu_in(h))
    shp.fill.solid(); shp.fill.fore_color.rgb = fill
    if line is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = line
        shp.line.width = Pt(0.75)
    return shp

def add_header(slide, section, title, page_no):
    add_rect(slide, 0, 0, 12.6, 0.52, NAVY)
    add_rect(slide, 0, 0.52, 12.6, 0.045, GOLD)
    add_textbox(slide, 0.55, 0.08, 4.0, 0.3, '课题组 AI 工具调研', 9, WHITE)
    add_textbox(slide, 10.65, 0.08, 1.2, 0.3, f'{page_no:02d}', 9, WHITE, align=PP_ALIGN.RIGHT)
    add_textbox(slide, 0.68, 0.82, 1.15, 0.28, section, 9, GREEN, bold=True)
    add_textbox(slide, 0.68, 1.02, 8.8, 0.5, title, 24, NAVY, bold=True)
    add_rect(slide, 0.68, 1.57, 1.0, 0.05, GOLD)

def add_bullets(slide, x, y, w, h, items, size=14, color=DARK, bullet_color=GREEN, gap=0.35):
    for i, item in enumerate(items):
        yy = y + i * gap
        add_rect(slide, x, yy + 0.09, 0.08, 0.08, bullet_color, radius=True)
        tb = slide.shapes.add_textbox(emu_in(x+0.18), emu_in(yy), emu_in(w-0.18), emu_in(0.28))
        tf = tb.text_frame; tf.clear()
        p = tf.paragraphs[0]
        p.text = item
        p.font.name = 'Microsoft YaHei'
        p.font.size = Pt(size)
        p.font.color.rgb = color
        tf.margin_left = tf.margin_right = 0
        tf.margin_top = tf.margin_bottom = 0

def add_card(slide, x, y, w, h, title, body, accent=GREEN):
    add_rect(slide, x, y, w, h, WHITE, MID, radius=True)
    add_rect(slide, x, y, 0.08, h, accent)
    add_textbox(slide, x+0.25, y+0.18, w-0.45, 0.32, title, 14, accent, True)
    # body as wrapped lines
    tb = slide.shapes.add_textbox(emu_in(x+0.25), emu_in(y+0.58), emu_in(w-0.45), emu_in(h-0.72))
    tf = tb.text_frame; tf.clear(); tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = body
    p.font.name = 'Microsoft YaHei'; p.font.size = Pt(11.5); p.font.color.rgb = DARK
    tf.margin_left = tf.margin_right = 0
    return tb

def add_table(slide, x, y, w, h, data, col_widths=None, font_size=9.5, header_fill=NAVY, first_col_fill=None):
    rows, cols = len(data), len(data[0])
    table_shape = slide.shapes.add_table(rows, cols, emu_in(x), emu_in(y), emu_in(w), emu_in(h))
    table = table_shape.table
    if col_widths:
        for j, cw in enumerate(col_widths):
            table.columns[j].width = emu_in(cw)
    for r in range(rows):
        for c in range(cols):
            cell = table.cell(r, c)
            cell.text = str(data[r][c])
            cell.margin_left = emu_in(0.05); cell.margin_right = emu_in(0.05)
            cell.margin_top = emu_in(0.03); cell.margin_bottom = emu_in(0.03)
            for p in cell.text_frame.paragraphs:
                p.font.name = 'Microsoft YaHei'
                p.font.size = Pt(font_size if r else font_size+0.5)
                p.font.color.rgb = WHITE if r == 0 else DARK
                p.alignment = PP_ALIGN.CENTER if r == 0 else PP_ALIGN.LEFT
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = header_fill
            elif first_col_fill and c == 0:
                cell.fill.fore_color.rgb = first_col_fill
                for p in cell.text_frame.paragraphs:
                    p.font.color.rgb = NAVY; p.font.bold = True
            else:
                cell.fill.fore_color.rgb = RGBColor(249, 252, 253) if r % 2 else WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return table_shape

def add_picture_fit(slide, img_path, x, y, w, h, line=True):
    from PIL import Image
    img = Image.open(img_path)
    iw, ih = img.size
    box_ratio, img_ratio = w/h, iw/ih
    if img_ratio > box_ratio:
        ww = w; hh = w / img_ratio
        xx = x; yy = y + (h-hh)/2
    else:
        hh = h; ww = h * img_ratio
        xx = x + (w-ww)/2; yy = y
    pic = slide.shapes.add_picture(str(img_path), emu_in(xx), emu_in(yy), width=emu_in(ww), height=emu_in(hh))
    if line:
        pic.line.color.rgb = MID; pic.line.width = Pt(0.75)
    return pic

def duplicate_slide(prs, slide_index):
    source = prs.slides[slide_index]
    blank_layout = prs.slide_layouts[6]
    dest = prs.slides.add_slide(blank_layout)
    for shape in source.shapes:
        newel = deepcopy(shape.element)
        dest.shapes._spTree.insert_element_before(newel, 'p:extLst')
    for rel in source.part.rels.values():
        if 'notesSlide' not in rel.reltype:
            dest.part.rels.add_relationship(rel.reltype, rel._target, rel.rId)
    return dest

def clear_slide(slide):
    spTree = slide.shapes._spTree
    for shp in list(slide.shapes):
        spTree.remove(shp.element)

# Update directory slide labels if possible.
dir_texts = ['汇报主结论', '购买渠道对比', '预算与额度测算', '中转价格与截图', '采购落地与风险', '推荐方案']
idx = 0
for shape in prs.slides[1].shapes:
    if hasattr(shape, 'text') and shape.text.strip() in ['汇报主结论','四类购买渠道','预算与额度测算','推荐采购组合','标题文字内容']:
        if idx < len(dir_texts):
            shape.text = dir_texts[idx]
            idx += 1

# Create content slides with the deck's blank layout; theme and master remain attached to the presentation.
content_slides = []
for _ in range(9):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    add_rect(s, 0, 0, 12.6, 7.09, LIGHT)
    content_slides.append(s)

# Slide 3: conclusion
s = content_slides[0]
add_header(s, '01 / 主结论', '不是三选一，而是分层采购', 3)
add_card(s, 0.75, 1.95, 3.35, 1.45, '个人提效', 'ChatGPT Plus 解决个人写作、读文档、代码辅助和轻量调研。2000 RMB/月约等于 13-14 个月个人订阅。', GREEN)
add_card(s, 4.35, 1.95, 3.35, 1.45, '团队治理', 'Business 解决团队席位、共享 GPT/知识库、集中账单、成员管理、MFA/SSO 与组织资产交接。', TEAL)
add_card(s, 7.95, 1.95, 3.35, 1.45, '程序调用', '官方 API/胜算云解决脚本、RAG、批量摘要、分类等按量调用，预算要按 token 与工具调用单独管理。', GOLD)
add_rect(s, 0.95, 4.05, 10.7, 1.1, WHITE, MID, radius=True)
add_textbox(s, 1.25, 4.22, 10.1, 0.55, '建议组合：核心成员配 Plus；正式团队协作评估 Business；开发调用单独建 API 预算；胜算云/Unity2 仅做低敏试验和备选通道。', 19, NAVY, True, PP_ALIGN.CENTER)
add_bullets(s, 1.35, 5.55, 10.2, 0.8, ['2000 RMB/月适合 20 人轻量试点，不适合作为 20 人无限使用额度。', '预算控制重点是月度额度、日预警、单日硬上限，以及低成本模型优先。'], 13.5)

# Slide 4: channels table
s = content_slides[1]
add_header(s, '02 / 渠道', '四类购买渠道对比', 4)
channel_data = [
 ['渠道','定位','适合场景','关键限制 / 注意点'],
 ['ChatGPT Plus','个人订阅制，偏个人效率工具','写作、读论文/文档、代码辅助、轻量调研','不含 API 额度，不能多人共享；消息次数为动态限制'],
 ['ChatGPT Business','团队订阅制，偏组织治理和数据边界','多人协作、共享 GPT/知识库、集中账单、成员管理','从 2 用户起；预算按席位算，API 仍需另购'],
 ['Tokeness / 胜算云 / Unity2','支付和模型路由更方便，适合小额试错','Codex/Cline/Claude Code 接入、低敏数据试验、多模型对比','需核验授权链路、日志、价格倍率、合同发票与停服处理'],
 ['官方 API','按 token 和工具调用计费，可量化、可限额','后端服务、脚本自动化、批量摘要/分类、RAG、内部工具','没有 ChatGPT 网页体验；长上下文、reasoning、搜索和图片另耗费']]
add_table(s, 0.65, 1.85, 11.3, 4.55, channel_data, [1.7,2.2,3.2,4.2], font_size=8.7, first_col_fill=RGBColor(232, 242, 241))
add_textbox(s, 0.75, 6.48, 10.9, 0.25, '口径提醒：订阅制是账号权益，API/中转站按量模式才是可换算调用量。', 10.5, GRAY)

# Slide 5: budget coverage
s = content_slides[2]
add_header(s, '03 / 预算', '2000 RMB/月能覆盖什么', 5)
budget_data = [
 ['方案','2000 RMB 大致覆盖范围','对 20 人试用的含义'],
 ['ChatGPT Plus','约 13-14 个月个人订阅，按 20 USD/月估算','20 人都配 Plus 约 2900 RMB/月；2000 更适合核心成员或轮换试用'],
 ['ChatGPT Business','约 14.7 个 user-month；2 人约 7.4 个月','不适合作为完整年度团队采购预算，可做短周期评估'],
 ['官方 API','约 276 USD API 预算，可设置项目预算、Key 和上限','适合统一接到工具/脚本中按实际消耗分摊'],
 ['胜算云按量','若按上游 API 成本 +10% 平台费，可用量约官方 API 的 91%','适合低敏开发试验，正式采购前以后台价格、合同、发票为准']]
add_table(s, 0.72, 1.82, 11.15, 4.25, budget_data, [1.65,4.6,4.9], font_size=9.2, first_col_fill=RGBColor(236,244,238))
add_rect(s, 0.72, 6.23, 11.15, 0.48, NAVY, radius=True)
add_textbox(s, 0.95, 6.29, 10.7, 0.28, '20 人预算建议：普通成员 50-100 RMB/月；核心开发成员 150-300 RMB/月；日预警 10-20 RMB，单日硬上限 50 RMB。', 12, WHITE, True, PP_ALIGN.CENTER)

# Slide 6: API calculations
s = content_slides[3]
add_header(s, '04 / 测算', 'API 调用量测算：优先控制长输出和高推理任务', 6)
api_data = [
 ['模型','轻量问答\n1K输入+1K输出','常规工作\n3K输入+1K输出','长文/代码\n20K输入+4K输出','建议用途'],
 ['GPT-5.5','约 7,900 次','约 6,100 次','约 1,250 次','高价值复杂任务、关键代码、重要报告'],
 ['GPT-5.4','约 15,800 次','约 12,300 次','约 2,500 次','性价比更好的专业任务'],
 ['GPT-5.4 mini','约 52,500 次','约 40,900 次','约 8,360 次','批量摘要、分类、检索增强、低成本工具调用']]
add_table(s, 0.75, 1.85, 11.0, 3.25, api_data, [1.55,2.0,2.0,2.0,3.45], font_size=9.2, first_col_fill=RGBColor(235,242,246))
add_card(s, 0.85, 5.55, 5.1, 0.92, '测算口径', '2000 RMB≈276 USD，仅计算文本输入和输出 token，不含税费、汇损、reasoning tokens、搜索、图片、语音、容器和文件搜索。', TEAL)
add_card(s, 6.25, 5.55, 5.1, 0.92, '中转折算', '如果胜算云按“官方 API 成本 ×1.1”估算，调用量约为上表的 91%；如后台显示优惠，应以后续核验更新。', GOLD)

# Slide 7: heatmap picture
s = content_slides[4]
add_header(s, '05 / 价格', '中转站按量价格热力表', 7)
add_picture_fit(s, asset_dir/'p03_img01.png', 0.85, 1.75, 10.9, 4.62)
add_textbox(s, 0.95, 6.47, 10.55, 0.27, '读法：优先看输出价。长文、代码生成和深度推理往往输出 token 更多，输出单价差异会直接放大月度成本。', 11, GRAY, align=PP_ALIGN.CENTER)

# Slide 8: pricing summary
s = content_slides[5]
add_header(s, '06 / 价格', '价格对比的采购含义', 8)
price_data = [
 ['类别','平台/分组','代表模型','输入价','输出价','一句话判断'],
 ['GPT 高端低价','Unity2 codex','GPT-5.5','¥2','¥12','高端 GPT 截图最低输出价'],
 ['GPT 高端低价','Tokeness','GPT-5.5','¥3.5','¥21','低价按量，适合低敏试用'],
 ['GPT 官方/近官方','胜算云 / Unity2 official','GPT-5.5','¥35-37.5','¥210-225','优先看稳定性与合规'],
 ['GPT 通用低价','Unity2 codex','GPT-5.4','¥1','¥6','常规 GPT 任务性价比高'],
 ['GPT 轻量模型','Tokeness / 胜算云','GPT-5.4 mini / Nano','¥0.525-1.4','¥3.15-8.75','适合批量摘要、分类、检索增强'],
 ['Claude 低价','Unity2 claude-kiro','Claude Opus','¥3','¥15','适合工具链试用']]
add_table(s, 0.65, 1.75, 11.35, 4.35, price_data, [1.55,2.2,1.75,1.0,1.05,3.8], font_size=8.0, first_col_fill=RGBColor(236,244,238))
add_textbox(s, 0.75, 6.32, 10.9, 0.42, '套餐补充：Unity2 有日卡/周卡/月卡和团队套餐；Tokeness/胜算云以按量价格为主。正式采购前以后台、合同、发票和服务条款为准。', 10.5, GRAY)

# Slide 9: procurement screenshots
s = content_slides[6]
add_header(s, '07 / 落地', '购买路径与页面截图', 9)
add_textbox(s, 0.8, 1.65, 5.2, 0.3, '胜算云页面截图', 13, NAVY, True)
add_picture_fit(s, asset_dir/'p05_img01.png', 0.8, 2.0, 5.1, 2.05)
add_textbox(s, 6.35, 1.65, 5.2, 0.3, 'Tokeness 页面截图', 13, NAVY, True)
add_picture_fit(s, asset_dir/'p05_img02.png', 6.35, 2.0, 5.1, 2.05)
add_bullets(s, 0.95, 4.55, 10.8, 1.4, [
 'GPT 官方：Plus 可由个人订阅；Business 按团队席位购买，涉及外币支付、发票、税费和企业账号管理。',
 '官方 API：以项目为单位创建 Key 和预算，适合内部脚本、机器人、RAG 或自动化流程。',
 '胜算云、Tokeness、Unity2：支付便利，支持模型路由和小额试错，需继续核验具体模型价格与稳定性。'], 12.2, gap=0.42)

# Slide 10: Unity2 screenshots
s = content_slides[7]
add_header(s, '08 / 补充', 'Unity2 模型与套餐截图', 10)
for title, img, x, y in [
    ('Claude 模型价格', 'p06_img01.png', 0.75, 1.70),
    ('GPT 模型价格', 'p06_img02.png', 6.35, 1.70),
    ('个人版套餐', 'p07_img01.png', 0.75, 4.40),
    ('团队套餐', 'p07_img02.png', 6.35, 4.40)]:
    add_textbox(s, x, y, 4.8, 0.25, title, 11.5, NAVY, True)
    add_picture_fit(s, asset_dir/img, x, y+0.32, 5.05, 1.85)

# Slide 11: risk and recommendation
s = content_slides[8]
add_header(s, '09 / 风险', '风险控制清单与推荐采购组合', 11)
risk_data = [
 ['风险点','建议控制动作'],
 ['额度失控','所有 API/中转站 Key 设置月度预算、单日预警、单日硬上限；关键 Key 不共享。'],
 ['数据安全','高敏数据优先官方企业方案或官方 API；中转站使用前脱敏，并确认 prompt/response 日志策略。'],
 ['价格变化','采购前以支付页、后台价格页、合同和发票为准；汇率、税费、手续费单独列示。'],
 ['服务连续性','中转站保留官方 API 回退方案；确认停服、余额异常、模型下架和退款处理规则。'],
 ['账号合规','Plus 不做多人共享账号；团队资料和组织资产优先用 Business 或企业方案管理。']]
add_table(s, 0.72, 1.75, 6.25, 4.7, risk_data, [1.45,4.8], font_size=8.9, first_col_fill=RGBColor(246,239,229), header_fill=RED)
add_card(s, 7.35, 1.82, 3.75, 1.1, '第一阶段：轻量试点', '2000 RMB/月作为 20 人轻量试点预算，普通成员设 50-100 RMB/月。', GREEN)
add_card(s, 7.35, 3.12, 3.75, 1.1, '第二阶段：正式协作', '如团队沉淀知识库、共享 GPT 和组织资产，再评估 Business 席位。', TEAL)
add_card(s, 7.35, 4.42, 3.75, 1.1, '第三阶段：开发调用', 'API/中转站独立预算，低敏试验走胜算云/Unity2，高敏与生产保留官方回退。', GOLD)
add_textbox(s, 7.3, 6.02, 3.95, 0.34, '汇报话术：买 Plus 是个人效率，买 Business 是团队治理，买 API 是可计量的程序调用。', 10.5, GRAY)

# Move existing thank-you slide to the end after appended slides.
sldIdLst = prs.slides._sldIdLst
sld_ids = list(sldIdLst)
# Original ending slide is third in original deck, currently index 2 in sldId list.
end = sld_ids[2]
sldIdLst.remove(end)
sldIdLst.append(end)

# Save to same target. Create a backup first.
backup = root / 'Codex购买方案_汇报版_按模板生成_修改前备份.pptx'
if not backup.exists():
    import shutil
    shutil.copy2(ppt_path, backup)
prs.save(str(ppt_path))
print(ppt_path)
