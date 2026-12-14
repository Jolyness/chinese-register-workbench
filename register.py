# -*- coding: utf-8 -*-
"""中文语体诊断、可读性与口语/书面/学术互转。"""

from __future__ import annotations

import os
import re
from typing import Any

import jieba

# 诊断用标记（越靠前越像该语体）
SPOKEN = [
    "啊", "呀", "呢", "吧", "嘛", "啦", "呗", "嗯", "这个", "那个", "然后",
    "就是", "觉得", "挺", "超级", "好好", "咋", "啥", "咱们", "搞定", "事儿",
    "真的", "赶紧", "一下子", "有点", "特别", "好吧", "对吧", "反正",
]
WRITTEN = [
    "因此", "然而", "此外", "从而", "以及", "对于", "关于", "通过", "进行",
    "予以", "具有", "较为", "显著", "同时", "并且", "由于", "故而", "据此",
]
ACADEMIC = [
    "本研究", "本文", "结果表明", "笔者认为", "综上所述", "假设", "样本",
    "显著性", "框架", "机制", "维度", "由此可见", "探讨", "分析表明",
    "在一定程度上", "具有重要意义",
]

# 长词优先替换
TO_WRITTEN = [
    ("时间真的超级紧", "时间较为紧迫"),
    ("老师会不高兴", "可能引起教师的负面评价"),
    ("这个事儿挺麻烦的", "该事项较为复杂"),
    ("咱们得赶紧搞定", "我们需要及时完成"),
    ("大家好好准备一下", "各方应充分准备"),
    ("我觉得", "笔者认为"),
    ("咱们", "我们"),
    ("搞定", "完成"),
    ("事儿", "事项"),
    ("啥", "什么"),
    ("咋", "如何"),
    ("超级", "极为"),
    ("挺", "较为"),
    ("赶紧", "及时"),
    ("真的", "确实"),
    ("然后", "随后"),
    ("但是", "然而"),
    ("所以", "因此"),
    ("因为", "由于"),
    ("另外", "此外"),
    ("有点", "略有"),
    ("特别", "尤为"),
    ("好好", "充分"),
    ("一下子", "迅速"),
    ("不然", "否则"),
    ("反正", "总之"),
    ("这个", "该"),
    ("那个", "上述"),
]

TO_SPOKEN = [
    ("在一定程度上", "有点"),
    ("具有重要意义", "挺重要的"),
    ("综上所述", "总的来说"),
    ("由此可见", "所以"),
    ("笔者认为", "我觉得"),
    ("本研究", "我们这个研究"),
    ("本文", "这篇文章"),
    ("结果表明", "结果就是"),
    ("分析表明", "看下来就是"),
    ("较为", "挺"),
    ("极为", "超级"),
    ("因此", "所以"),
    ("然而", "但是"),
    ("此外", "另外"),
    ("由于", "因为"),
    ("随后", "然后"),
    ("据此", "所以"),
    ("具有", "有"),
    ("进行", "做"),
    ("予以", "给"),
    ("显著", "特别明显"),
    ("探讨", "聊聊"),
    ("机制", "背后的原因"),
    ("我们需要及时完成", "咱们得赶紧搞定"),
    ("各方应充分准备", "大家好好准备一下吧"),
]

TO_ACADEMIC = [
    ("笔者认为", "本文认为"),
    ("因此", "由此可见"),
    ("随后", "进而"),
    ("此外", "与此同时"),
    ("该事项较为复杂", "该事项在操作层面存在一定复杂性"),
    ("我们需要及时完成", "有必要在既定时限内完成相应任务"),
    ("时间较为紧迫", "时间约束较为显著"),
    ("各方应充分准备", "相关主体应做好充分准备"),
    ("可能引起教师的负面评价", "或对教学评价产生不利影响"),
]


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[。！？!?；;])", text)
    return [p.strip() for p in parts if p.strip()]


def tokenize(text: str) -> list[str]:
    return [w for w in jieba.lcut(clean(text)) if w.strip()]


def _hits(text: str, markers: list[str]) -> list[str]:
    found = []
    for m in markers:
        if m in text:
            found.append(m)
    return found


def diagnose(text: str) -> dict[str, Any]:
    text = clean(text)
    spoken = _hits(text, SPOKEN)
    written = _hits(text, WRITTEN)
    academic = _hits(text, ACADEMIC)
    scores = {
        "口语": len(spoken),
        "书面": len(written),
        "学术": len(academic),
    }
    # 没有任何标记时按句长粗判
    if sum(scores.values()) == 0:
        sents = split_sentences(text) or [text]
        avg = sum(len(s) for s in sents) / len(sents)
        label = "书面" if avg >= 28 else "口语"
    else:
        label = max(scores, key=scores.get)
        if (
            scores["学术"] >= 2
            and scores["学术"] + 1 >= scores["书面"]
            and scores["学术"] >= scores["口语"]
        ):
            label = "学术"
    return {
        "倾向": label,
        "口语标记": spoken,
        "书面标记": written,
        "学术标记": academic,
        "计数": scores,
    }


def readability(text: str) -> dict[str, Any]:
    text = clean(text)
    words = tokenize(text)
    sents = split_sentences(text) or ([text] if text else [])
    n_sent = max(len(sents), 1)
    n_word = max(len(words), 1)
    avg_sent = round(sum(len(re.sub(r"\s", "", s)) for s in sents) / n_sent, 1)
    ttr = round(len(set(words)) / n_word, 3)
    functionish = {"的", "了", "在", "是", "和", "就", "也", "都", "而", "及", "与", "或", "把", "被"}
    func_ratio = round(sum(1 for w in words if w in functionish) / n_word, 3)
    if avg_sent >= 40:
        level = "偏难"
    elif avg_sent <= 16:
        level = "偏易"
    else:
        level = "适中"
    return {
        "句子数": len(sents),
        "词数": len(words),
        "平均句长": avg_sent,
        "词汇多样性": ttr,
        "虚词比例": func_ratio,
        "难度": level,
    }


def _apply_pairs(text: str, pairs: list[tuple[str, str]]) -> tuple[str, list[tuple[str, str]]]:
    changes: list[tuple[str, str]] = []
    for src, dst in pairs:
        if src in text and src != dst:
            count = text.count(src)
            text = text.replace(src, dst)
            changes.append((src, dst if count == 1 else f"{dst} ×{count}"))
    return text, changes


def _strip_particles(text: str) -> tuple[str, int]:
    new, n = re.subn(r"(?<=[\u4e00-\u9fff])[啊呀呢吧嘛啦呗](?=[，。！？、\s]|$)", "", text)
    return new, n


def convert(text: str, target: str) -> dict[str, Any]:
    """target: 口语 / 书面 / 学术"""
    original = clean(text)
    out = original
    changes: list[tuple[str, str]] = []

    if target == "书面":
        out, changes = _apply_pairs(out, TO_WRITTEN)
        out, n = _strip_particles(out)
        if n:
            changes.append(("句末语气词", f"删除 {n} 处"))
    elif target == "口语":
        out, changes = _apply_pairs(out, TO_SPOKEN)
        if out and not re.search(r"[啊呢吧呀]$", out.rstrip("。！？")):
            # 轻量口语收尾：仅当原文偏书面且尚无语气词
            if diagnose(original)["倾向"] != "口语" and not out.endswith(("吧。", "啊。", "呢。")):
                if out.endswith("。"):
                    out = out[:-1] + "吧。"
                    changes.append(("句末", "补上语气词「吧」"))
    elif target == "学术":
        out, base_changes = _apply_pairs(out, TO_WRITTEN)
        out, n = _strip_particles(out)
        out, ac_changes = _apply_pairs(out, TO_ACADEMIC)
        changes = base_changes + ac_changes
        if n:
            changes.append(("句末语气词", f"删除 {n} 处"))
        if not out.startswith(("本文", "本研究")):
            out = "本文所讨论的内容如下：" + out
            changes.insert(0, ("语篇框架", "补上学术起句"))
        if "综上所述" not in out and "由此可见" not in out:
            if not out.endswith("。"):
                out += "。"
            out += "综上所述，上述表述体现了语体由口语向学术书面语的调整。"
            changes.append(("收束", "补上「综上所述」"))
    else:
        raise ValueError(f"未知目标语体：{target}")

    out = re.sub(r"，{2,}", "，", out)
    out = re.sub(r"。{2,}", "。", out)
    return {
        "原文": original,
        "改写": out,
        "替换": changes,
        "目标": target,
    }


def polish_with_deepseek(text: str, target: str, api_key: str | None = None) -> str:
    key = (api_key or os.getenv("DEEPSEEK_API_KEY", "")).strip()
    if not key:
        return "未配置 DEEPSEEK_API_KEY，已跳过 AI 精修。规则改写结果仍可直接使用。"
    try:
        from openai import OpenAI

        client = OpenAI(api_key=key, base_url="https://api.deepseek.com")
        resp = client.chat.completions.create(
            model="deepseek-chat",
            temperature=0.3,
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"你是汉语语体专家。请把用户文本改写成「{target}」语体，"
                        "保留原意，不要加解释，只输出改写后的正文。"
                    ),
                },
                {"role": "user", "content": text[:4000]},
            ],
        )
        return resp.choices[0].message.content or ""
    except Exception as e:  # noqa: BLE001
        return f"AI 精修失败：{e}"
