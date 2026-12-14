# -*- coding: utf-8 -*-
"""英语语体工作台 — 左右对照改写。"""

from __future__ import annotations

import html
import os

import streamlit as st
from dotenv import load_dotenv

from register import convert, diagnose, polish_with_deepseek, readability

load_dotenv()

st.set_page_config(
    page_title="英语语体工作台",
    page_icon="✎",
    layout="centered",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
<style>
  [data-testid="stSidebar"] { display: none; }
  header[data-testid="stHeader"] { background: transparent; }
  .stApp {
    background:
      radial-gradient(900px 420px at 10% -10%, rgba(232,165,75,0.16), transparent 55%),
      #14110e;
    color: #f4efe6;
  }
  .block-container { max-width: 920px; padding-top: 1.6rem; padding-bottom: 3rem; }
  h1, h2, h3, p, label, span { color: #f4efe6; }
  .mast {
    border-bottom: 1px solid rgba(244,239,230,0.18);
    padding-bottom: 0.9rem;
    margin-bottom: 1.1rem;
  }
  .kicker {
    letter-spacing: 0.22em;
    font-size: 0.72rem;
    color: #e8a54b;
    margin: 0 0 0.35rem 0;
  }
  .mast h1 {
    font-family: "Palatino Linotype", Palatino, "Songti SC", SimSun, serif;
    font-weight: 600;
    font-size: 2.35rem;
    letter-spacing: 0.04em;
    margin: 0;
    color: #f7f1e6 !important;
  }
  .lede { color: #cbbba6; margin: 0.45rem 0 0 0; line-height: 1.6; }
  div[data-testid="stRadio"] { margin-top: 0.2rem; }
  div[data-testid="stRadio"] label,
  div[data-testid="stRadio"] p { color: #f4efe6 !important; }
  /* 折叠标题默认是近白底。悬停时 Streamlit 会改成半透明，鼠标离开又回到白底。 */
  div[data-testid="stExpander"] details {
    background-color: #1c1814 !important;
    border-color: rgba(244, 239, 230, 0.22) !important;
  }
  div[data-testid="stExpander"] summary,
  div[data-testid="stExpander"] summary:hover,
  div[data-testid="stExpander"] summary:focus,
  div[data-testid="stExpander"] summary:focus-visible,
  div[data-testid="stExpander"] summary:active {
    background-color: #1c1814 !important;
    color: #f4efe6 !important;
  }
  div[data-testid="stExpander"] summary:hover {
    background-color: #2a241e !important;
  }
  div[data-testid="stExpander"] summary p,
  div[data-testid="stExpander"] summary span {
    color: #f4efe6 !important;
  }
  textarea {
    background: #f6f0e4 !important;
    color: #241c14 !important;
    border-radius: 2px !important;
    border: 1px solid #e0d3bf !important;
    font-family: "Songti SC", SimSun, "Noto Serif SC", serif !important;
    font-size: 1.05rem !important;
    line-height: 1.75 !important;
  }
  .stButton > button {
    background: #e8a54b;
    color: #1a140e;
    border: none;
    border-radius: 2px;
    font-weight: 700;
    letter-spacing: 0.12em;
    width: 100%;
    padding: 0.7rem 1rem;
  }
  .stButton > button:hover { background: #f0b65f; color: #1a140e; }
  .strip {
    display: flex;
    gap: 0;
    border: 1px solid rgba(244,239,230,0.16);
    margin: 0.4rem 0 1rem 0;
  }
  .cell { flex: 1; padding: 0.75rem 0.9rem; border-right: 1px solid rgba(244,239,230,0.16); }
  .cell:last-child { border-right: none; }
  .cell b { display: block; font-size: 0.72rem; letter-spacing: 0.08em; color: #cbbba6; font-weight: 500; }
  .cell span { font-family: "Palatino Linotype", Palatino, SimSun, serif; font-size: 1.35rem; }
  .desk { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin: 0.4rem 0 1rem 0; }
  .sheet {
    background: #f6f0e4;
    color: #241c14;
    min-height: 180px;
    padding: 1rem 1.05rem 1.15rem;
  }
  .sheet.ink { background: #211c17; color: #f6f0e4; border: 1px solid rgba(232,165,75,0.45); }
  .sheet .tag { font-size: 0.72rem; letter-spacing: 0.16em; margin: 0 0 0.6rem 0; color: #8a7358; }
  .sheet.ink .tag { color: #e8a54b; }
  .sheet .copy { margin: 0; line-height: 1.85; font-family: "Songti SC", SimSun, serif; font-size: 1.02rem; color: #241c14; }
  .sheet.ink .copy { color: #f6f0e4; }
  .chips { display: flex; flex-wrap: wrap; gap: 6px; margin: 0.2rem 0 0.8rem 0; }
  .chip {
    border: 1px solid rgba(244,239,230,0.28);
    padding: 0.15rem 0.5rem;
    font-size: 0.85rem;
    color: #f4efe6;
  }
  .swap {
    display: grid;
    grid-template-columns: 1fr auto 1fr;
    gap: 10px;
    align-items: baseline;
    padding: 0.45rem 0;
    border-bottom: 1px solid rgba(244,239,230,0.12);
    font-family: "Songti SC", SimSun, serif;
  }
  .swap i { color: #e8a54b; font-style: normal; }
  .note { color: #cbbba6; font-size: 0.92rem; }
  @media (max-width: 720px) {
    .desk, .strip { display: block; }
    .cell { border-right: none; border-bottom: 1px solid rgba(244,239,230,0.16); }
  }
</style>
""",
    unsafe_allow_html=True,
)

DEMO = (
    "Hey, I think this assignment is kinda hard, and we've gotta finish it soon "
    "or the teacher will be upset. The time is super tight, so let's just get it done, okay? "
    "There's a lot of stuff to read."
)


LABEL_ZH = {
    "Informal": "口语",
    "Formal": "书面",
    "Academic": "学术",
    "Easy": "容易",
    "Moderate": "中等",
    "Hard": "较难",
}
TARGET_CODE = {"书面": "Formal", "学术": "Academic", "口语": "Informal"}


def chips(words: list[str]) -> str:
    if not words:
        return '<span class="note">无</span>'
    return "".join(f'<span class="chip">{html.escape(w)}</span>' for w in words)


st.markdown(
    """
<div class="mast">
  <p class="kicker">英语语体</p>
  <h1>英语语体工作台</h1>
  <p class="lede">把一段英语从口语改到书面或学术。左边是原稿，右边是改稿，下面列出每一处替换。</p>
</div>
""",
    unsafe_allow_html=True,
)

target_label = st.radio("改成哪种语体", ["书面", "学术", "口语"], horizontal=True)
target = TARGET_CODE[target_label]
text = st.text_area("原稿", value=DEMO, height=150, label_visibility="collapsed")
run = st.button("生成改稿")

with st.expander("可选：DeepSeek 再润一版"):
    use_ai = st.checkbox("启用 AI 精修", value=False)
    api_key = st.text_input(
        "API 密钥",
        value=os.getenv("DEEPSEEK_API_KEY", ""),
        type="password",
    )

if not run:
    st.markdown(
        '<p class="note">上面这段是英语口语例子。选好语体后点「生成改稿」。</p>',
        unsafe_allow_html=True,
    )
elif not text.strip():
    st.warning("先写一点文字。")
else:
    diag = diagnose(text)
    read = readability(text)
    result = convert(text, target)
    after = diagnose(result["rewritten"])

    st.markdown(
        f"""
<div class="strip">
  <div class="cell"><b>现在更像</b><span>{html.escape(LABEL_ZH.get(diag["label"], diag["label"]))}</span></div>
  <div class="cell"><b>改完更像</b><span>{html.escape(LABEL_ZH.get(after["label"], after["label"]))}</span></div>
  <div class="cell"><b>难度</b><span>{html.escape(LABEL_ZH.get(str(read["level"]), str(read["level"])))}</span></div>
  <div class="cell"><b>平均句长</b><span>{read["avg_sentence_length"]}</span></div>
</div>
<p class="kicker">口语标记</p>
<div class="chips">{chips(diag["informal"])}</div>
<p class="kicker">书面 / 学术标记</p>
<div class="chips">{chips(diag["formal"] + diag["academic"])}</div>
<div class="desk">
  <section class="sheet">
    <p class="tag">原稿</p>
    <p class="copy">{html.escape(result["source"])}</p>
  </section>
  <section class="sheet ink">
    <p class="tag">改稿 · {html.escape(target_label)}</p>
    <p class="copy">{html.escape(result["rewritten"])}</p>
  </section>
</div>
<p class="note">Flesch {read["flesch"]} · 词数 {read["words"]} · 词汇多样性 {read["ttr"]} · 功能词比例 {read["function_ratio"]}</p>
""",
        unsafe_allow_html=True,
    )

    st.markdown('<p class="kicker">替换</p>', unsafe_allow_html=True)
    if result["changes"]:
        rows = []
        for src, dst in result["changes"]:
            rows.append(
                "<div class='swap'>"
                f"<span>{html.escape(src)}</span><i>→</i><span>{html.escape(str(dst))}</span>"
                "</div>"
            )
        st.markdown("".join(rows), unsafe_allow_html=True)
    else:
        st.markdown('<p class="note">没有可替换的片段，原文已经接近目标语体。</p>', unsafe_allow_html=True)

    if use_ai:
        st.markdown('<p class="kicker">AI 精修</p>', unsafe_allow_html=True)
        st.markdown(
            f'<section class="sheet ink"><p class="copy">{html.escape(polish_with_deepseek(text, target, api_key or None))}</p></section>',
            unsafe_allow_html=True,
        )
