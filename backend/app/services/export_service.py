"""
回答导出服务：支持 PDF 和 Markdown 两种格式

PDF 使用 fpdf2 生成，支持中文（需中文字体）
Markdown 直接写入原始内容
"""
import io
import re
import logging
from datetime import datetime
from fpdf import FPDF
import os

logger = logging.getLogger(__name__)

# 中文字体搜索路径
_FONT_PATHS = [
    os.path.join(os.path.dirname(__file__), "..", "..", "fonts", "NotoSansSC-Regular.ttf"),
    "C:/Windows/Fonts/msyh.ttc",
    "C:/Windows/Fonts/simsun.ttc",
    "C:/Windows/Fonts/simhei.ttf",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
]

_CHINESE_FONT = None
for fp in _FONT_PATHS:
    if os.path.exists(fp):
        _CHINESE_FONT = fp
        logger.info(f"使用中文字体: {fp}")
        break

if not _CHINESE_FONT:
    logger.warning("未找到中文字体，PDF 中的中文可能无法正常显示")


class ExportService:
    """回答导出服务"""

    @staticmethod
    def generate_markdown(content: str, title: str = "AI回答") -> bytes:
        """生成 Markdown 格式内容"""
        md = f"""# {title}

> 导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> 由 Godot AI 助手生成

---

{content}
"""
        return md.encode("utf-8")

    @staticmethod
    def generate_pdf(content: str, title: str = "AI回答") -> bytes:
        """生成 PDF 格式文件"""
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # 设置中文字体
        if _CHINESE_FONT:
            pdf.add_font("CJK", "", _CHINESE_FONT)
            pdf.add_font("CJK", "B", _CHINESE_FONT)
            body_font = "CJK"
            title_font = "CJK"
        else:
            body_font = "Helvetica"
            title_font = "Helvetica"

        # 标题
        pdf.set_font(title_font, "B", 16)
        pdf.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT", align="C")
        pdf.ln(2)

        # 元信息
        pdf.set_font(body_font, "", 9)
        pdf.set_text_color(128, 128, 128)
        pdf.cell(0, 6, f"导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  |  由 Godot AI 助手生成",
                 new_x="LMARGIN", new_y="NEXT")
        pdf.ln(4)

        # 分割线
        pdf.set_draw_color(200, 200, 200)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

        pdf.set_text_color(0, 0, 0)
        pdf.set_font(body_font, "", 10)

        # 逐行渲染内容
        lines = content.split('\n')
        in_code_block = False
        code_buffer = []

        for line in lines:
            # 代码块处理
            if line.strip().startswith('```'):
                if in_code_block:
                    # 结束代码块：渲染缓冲的代码
                    ExportService._render_code_block(pdf, body_font, code_buffer)
                    code_buffer = []
                    in_code_block = False
                else:
                    in_code_block = True
                continue

            if in_code_block:
                code_buffer.append(line)
                continue

            # 标题处理
            if line.startswith('### ') and _CHINESE_FONT:
                pdf.set_font(title_font, "B", 11)
                pdf.cell(0, 7, ExportService._sanitize(line[4:]), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font(body_font, "", 10)
                pdf.ln(1)
            elif line.startswith('## ') and _CHINESE_FONT:
                pdf.set_font(title_font, "B", 13)
                pdf.cell(0, 8, ExportService._sanitize(line[3:]), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font(body_font, "", 10)
                pdf.ln(2)
            elif line.startswith('# ') and _CHINESE_FONT:
                pdf.set_font(title_font, "B", 14)
                pdf.cell(0, 9, ExportService._sanitize(line[2:]), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font(body_font, "", 10)
                pdf.ln(2)
            elif line.strip().startswith('- ') or line.strip().startswith('* '):
                # 列表项
                pdf.cell(5, 6, "•", new_x="RIGHT")
                pdf.multi_cell(0, 6, ExportService._sanitize(line.strip()[2:]), new_x="LMARGIN", new_y="NEXT")
            elif line.strip() == '':
                pdf.ln(3)
            else:
                pdf.multi_cell(0, 6, ExportService._sanitize(line), new_x="LMARGIN", new_y="NEXT")

        return bytes(pdf.output())

    @staticmethod
    def _render_code_block(pdf: FPDF, font: str, lines: list[str]):
        """渲染代码块为带背景色的区域"""
        if not lines:
            return
        pdf.ln(2)
        pdf.set_fill_color(240, 240, 245)
        pdf.set_text_color(40, 40, 40)
        pdf.set_font(font, "", 8)
        for code_line in lines:
            pdf.cell(10, 5, "", new_x="RIGHT")  # 缩进
            pdf.cell(0, 5, ExportService._sanitize(code_line[:120]), new_x="LMARGIN", new_y="NEXT", fill=True)
        pdf.set_text_color(0, 0, 0)
        pdf.set_font(font, "", 10)
        pdf.ln(3)

    @staticmethod
    def _sanitize(text: str) -> str:
        """清理文本以兼容 PDF（移除不支持的字符）"""
        # 移除不可打印字符但保留中文和常见符号
        result = []
        for ch in text:
            if ord(ch) < 32 and ch not in ('\n', '\r', '\t'):
                continue
            result.append(ch)
        return ''.join(result)

    @staticmethod
    def generate_filename(content: str, ext: str) -> str:
        """根据内容生成有意义的文件名"""
        # 取前50字符作为文件名基础
        clean = re.sub(r'[\\/:*?"<>|]', '_', content[:50])
        clean = re.sub(r'\s+', '_', clean)
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"GodotAI_{ts}_{clean}.{ext}"


# 全局实例
export_service = ExportService()
