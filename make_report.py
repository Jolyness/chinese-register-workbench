# -*- coding: utf-8 -*-
"""生成作业 Word：张三_中文语体工作台.docx"""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Pt


def font(run, name="宋体", size=12, bold=False):
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)


def heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    for run in p.runs:
        font(run, "黑体", 16 if level == 1 else 14, True)


def para(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(text)
    font(run)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Pt(24)


def main():
    out = Path(__file__).resolve().parent.parent / "张三_中文语体工作台.docx"
    doc = Document()
    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = title.add_run("张三_中文语体工作台")
    font(r, "黑体", 18, True)

    sub = doc.add_paragraph()
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = sub.add_run("个人小项目作业提交文档")
    font(r)

    heading(doc, "一、项目简介")
    para(
        doc,
        "本项目为「中文语体工作台」，面向汉语写作、语体教学和稿件修改。"
        "用户输入一段中文后，系统判断它更接近口语、书面语还是学术语体，"
        "并给出可读性指标，再按目标语体做对照改写。与已完成的「中文文本分析助手」"
        "不同：前者侧重分词、关键词、情感和词云，本项目侧重语体差异与改写效果。",
    )

    heading(doc, "二、功能介绍")
    items = [
        "语体诊断：统计口语、书面、学术标记，给出当前倾向。",
        "可读性：平均句长、词汇多样性、虚词比例和难度（偏易 / 适中 / 偏难）。",
        "语体转换：在口语、书面、学术三种目标之间规则改写，左右对照展示。",
        "替换清单：列出被替换的片段，方便课堂讲解「改了哪里」。",
        "可选 AI 精修：配置 DeepSeek 后，按目标语体再生成一版。规则转换不依赖网络。",
    ]
    for i, item in enumerate(items, 1):
        p = doc.add_paragraph()
        run = p.add_run(f"{i}. {item}")
        font(run)
        p.paragraph_format.line_spacing = 1.5

    heading(doc, "三、运行说明")
    for step in [
        "安装 Python 3.9 及以上。",
        "进入文件夹「中文语体工作台」。",
        "执行 pip install -r requirements.txt。",
        "执行 streamlit run app.py。若 8501 端口被占用，加上 --server.port 8502。",
        "浏览器打开 http://localhost:8501 （或 8502）。",
        "粘贴文本，选择「书面 / 学术 / 口语」，点击「诊断并转换」。",
    ]:
        p = doc.add_paragraph(style="List Number")
        run = p.add_run(step)
        font(run)

    heading(doc, "四、代码文件")
    for name, desc in [
        ("app.py", "Streamlit 网页界面"),
        ("register.py", "语体诊断、可读性与转换规则"),
        ("requirements.txt", "依赖列表"),
        ("README.md", "运行与部署说明"),
        (".env.example", "可选的 DeepSeek 密钥示例，不含真实密钥"),
    ]:
        p = doc.add_paragraph()
        run = p.add_run(f"· {name}：{desc}")
        font(run)

    para(doc, "GitHub 仓库地址（部署后填写）：https://github.com/你的用户名/chinese-register-workbench")

    heading(doc, "五、网站网址")
    para(doc, "在线演示网址（部署后填写）：")
    para(doc, "本地演示地址：http://localhost:8502")

    heading(doc, "六、创意与效果说明")
    para(
        doc,
        "创意上，项目抓住语言专业里很具体的需求：同一意思在口语、书面语和学术语体中说法不同。"
        "页面不只给一个改写结果，还标出替换项，适合课堂上讲「为什么要改」。",
    )
    para(
        doc,
        "效果上，内置口语示例一点即可看到书面化和学术化结果，不配置 API、不联网也能演示。"
        "规则改写覆盖常见教学例句，复杂长文可再打开 DeepSeek 精修。",
    )
    doc.save(out)
    print(out)


if __name__ == "__main__":
    main()
