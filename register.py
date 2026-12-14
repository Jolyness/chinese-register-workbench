# -*- coding: utf-8 -*-
"""English register: informal / formal / academic diagnosis, readability, and rewrite."""

from __future__ import annotations

import os
import re
from typing import Any

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
SENT_RE = re.compile(r"[.!?]+")

INFORMAL = [
    "gonna", "wanna", "gotta", "kinda", "sorta", "yeah", "yep", "nope",
    "okay", "ok", "stuff", "kids", "a lot of", "lots of", "i think",
    "you know", "sort of", "pretty", "super", "really", "cool", "awesome",
    "hey", "like",
]
FORMAL = [
    "therefore", "however", "moreover", "furthermore", "in addition",
    "nevertheless", "consequently", "regarding", "thus", "hence",
    "whereas", "it appears", "a large number of",
]
ACADEMIC = [
    "this study", "this paper", "the present paper", "the results indicate",
    "it is argued", "this paper argues", "hypothesis", "literature",
    "in conclusion", "to some extent", "framework", "findings",
    "the analysis suggests", "empirical",
]

# Longer phrases first so they are not broken by shorter substitutions.
TO_FORMAL = [
    ("a lot of stuff", "a great deal of material"),
    ("lots of stuff", "a great deal of material"),
    ("we've gotta finish", "we need to complete"),
    ("gotta finish", "need to complete"),
    ("get it done", "complete the task"),
    ("kinda hard", "rather difficult"),
    ("sorta hard", "rather difficult"),
    ("super tight", "extremely limited"),
    ("will be upset", "will be dissatisfied"),
    ("a lot of", "a large number of"),
    ("lots of", "many"),
    ("gonna", "going to"),
    ("wanna", "want to"),
    ("gotta", "have to"),
    ("kinda", "rather"),
    ("sorta", "rather"),
    ("I think", "it appears"),
    ("you know", ""),
    ("yeah", "yes"),
    ("yep", "yes"),
    ("awesome", "impressive"),
    ("cool", "satisfactory"),
    ("super", "extremely"),
    ("really", "certainly"),
    ("kids", "children"),
    ("stuff", "material"),
    ("okay?", "."),
    ("okay", ""),
    ("hey,", ""),
    ("hey", ""),
]

TO_INFORMAL = [
    ("the present paper discusses the following point:", "so,"),
    ("in conclusion, the wording above has been adjusted toward academic prose.", ""),
    ("this paper argues that", "I think"),
    ("it appears", "I think"),
    ("a large number of", "a lot of"),
    ("a great deal of material", "a lot of stuff"),
    ("need to complete", "gotta finish"),
    ("complete the task", "get it done"),
    ("rather difficult", "kinda hard"),
    ("extremely limited", "super tight"),
    ("will be dissatisfied", "will be upset"),
    ("going to", "gonna"),
    ("want to", "wanna"),
    ("have to", "gotta"),
    ("children", "kids"),
    ("material", "stuff"),
    ("therefore", "so"),
    ("however", "but"),
    ("moreover", "also"),
    ("furthermore", "also"),
    ("in addition", "also"),
    ("nevertheless", "but"),
    ("consequently", "so"),
    ("thus", "so"),
    ("extremely", "super"),
    ("certainly", "really"),
    ("impressive", "awesome"),
    ("satisfactory", "cool"),
    ("difficult", "hard"),
]

TO_ACADEMIC = [
    ("it appears", "this paper argues that"),
    ("therefore", "thus"),
    ("also", "furthermore"),
    ("because", "since"),
    ("show", "demonstrate"),
    ("important", "significant"),
    ("about", "concerning"),
    ("difficult", "challenging"),
    ("a large number of", "a substantial amount of"),
]

CONTRACTIONS = [
    (r"\bcan't\b", "cannot"),
    (r"\bwon't\b", "will not"),
    (r"\bdon't\b", "do not"),
    (r"\bdoesn't\b", "does not"),
    (r"\bdidn't\b", "did not"),
    (r"\bisn't\b", "is not"),
    (r"\baren't\b", "are not"),
    (r"\bwasn't\b", "was not"),
    (r"\bweren't\b", "were not"),
    (r"\bhaven't\b", "have not"),
    (r"\bhasn't\b", "has not"),
    (r"\bhadn't\b", "had not"),
    (r"\bI'm\b", "I am"),
    (r"\bit's\b", "it is"),
    (r"\bthat's\b", "that is"),
    (r"\bthere's\b", "there is"),
    (r"\bwe're\b", "we are"),
    (r"\bthey're\b", "they are"),
    (r"\byou're\b", "you are"),
    (r"\blet's\b", "let us"),
    (r"\bwe've\b", "we have"),
    (r"\bI've\b", "I have"),
    (r"\bI'd\b", "I would"),
    (r"\bwe'll\b", "we will"),
    (r"\bI'll\b", "I will"),
]


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text.strip())


def split_sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p.strip() for p in parts if p.strip()]


def tokenize(text: str) -> list[str]:
    return [w for w in WORD_RE.findall(clean(text))]


def _syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 1
    groups = re.findall(r"[aeiouy]+", w)
    count = max(1, len(groups))
    if w.endswith("e") and count > 1 and not w.endswith("le"):
        count -= 1
    return count


def _hits(text: str, markers: list[str]) -> list[str]:
    lowered = text.lower()
    found = []
    for marker in markers:
        if re.search(rf"(?<![a-z]){re.escape(marker)}(?![a-z])", lowered):
            found.append(marker)
    return found


def diagnose(text: str) -> dict[str, Any]:
    text = clean(text)
    informal = _hits(text, INFORMAL)
    formal = _hits(text, FORMAL)
    academic = _hits(text, ACADEMIC)
    scores = {
        "Informal": len(informal),
        "Formal": len(formal),
        "Academic": len(academic),
    }
    if sum(scores.values()) == 0:
        sentences = split_sentences(text) or [text]
        words = tokenize(text)
        avg = len(words) / max(len(sentences), 1)
        label = "Formal" if avg >= 18 else "Informal"
    else:
        label = max(scores, key=scores.get)
        if (
            scores["Academic"] >= 2
            and scores["Academic"] + 1 >= scores["Formal"]
            and scores["Academic"] >= scores["Informal"]
        ):
            label = "Academic"
    return {
        "label": label,
        "informal": informal,
        "formal": formal,
        "academic": academic,
        "counts": scores,
    }


def readability(text: str) -> dict[str, Any]:
    text = clean(text)
    words = tokenize(text)
    sentences = split_sentences(text) or ([text] if text else [])
    n_sent = max(len(sentences), 1)
    n_word = max(len(words), 1)
    avg_sent = round(len(words) / n_sent, 1)
    ttr = round(len({w.lower() for w in words}) / n_word, 3)
    functionish = {
        "the", "a", "an", "of", "to", "in", "on", "for", "and", "or", "but",
        "is", "are", "was", "were", "be", "with", "as", "by", "at", "from",
    }
    func_ratio = round(sum(1 for w in words if w.lower() in functionish) / n_word, 3)
    syllables = sum(_syllables(w) for w in words)
    flesch = 206.835 - 1.015 * (n_word / n_sent) - 84.6 * (syllables / n_word)
    flesch = round(flesch, 1)
    if flesch >= 60:
        level = "Easy"
    elif flesch >= 30:
        level = "Moderate"
    else:
        level = "Hard"
    return {
        "sentences": len(sentences),
        "words": len(words),
        "avg_sentence_length": avg_sent,
        "ttr": ttr,
        "function_ratio": func_ratio,
        "flesch": flesch,
        "level": level,
    }


def _apply_pairs(text: str, pairs: list[tuple[str, str]]) -> tuple[str, list[tuple[str, str]]]:
    changes: list[tuple[str, str]] = []
    for src, dst in pairs:
        pattern = re.compile(re.escape(src), re.IGNORECASE)
        matches = list(pattern.finditer(text))
        if not matches or src.lower() == dst.lower():
            continue
        text = pattern.sub(dst, text)
        shown = dst if dst else "（删除）"
        if len(matches) > 1:
            shown = f"{shown} ×{len(matches)}"
        changes.append((matches[0].group(0), shown))
    return text, changes


def _expand_contractions(text: str) -> tuple[str, list[tuple[str, str]]]:
    changes: list[tuple[str, str]] = []
    for pattern, repl in CONTRACTIONS:
        regex = re.compile(pattern, re.IGNORECASE)
        found = list(regex.finditer(text))
        if not found:
            continue
        text = regex.sub(repl, text)
        shown = repl if len(found) == 1 else f"{repl} ×{len(found)}"
        changes.append((found[0].group(0), shown))
    return text, changes


def _tidy(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"\s+([,.!?;:])", r"\1", text)
    text = re.sub(r"([.!?]){2,}", r"\1", text)
    text = re.sub(r",\s*,", ",", text)
    text = re.sub(r",\s*([.!?])", r"\1", text)
    text = re.sub(r"^[\s,;:]+", "", text)
    text = re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), text)
    return text.strip()


def convert(text: str, target: str) -> dict[str, Any]:
    """target: Informal / Formal / Academic"""
    original = clean(text)
    out = original
    changes: list[tuple[str, str]] = []

    if target == "Formal":
        out, changes = _apply_pairs(out, TO_FORMAL)
        out, extra = _expand_contractions(out)
        changes.extend(extra)
    elif target == "Informal":
        out, changes = _apply_pairs(out, TO_INFORMAL)
        if out and not re.search(r"[.!?]$", out):
            out += "."
    elif target == "Academic":
        out, base_changes = _apply_pairs(out, TO_FORMAL)
        out, extra = _expand_contractions(out)
        out, ac_changes = _apply_pairs(out, TO_ACADEMIC)
        changes = base_changes + extra + ac_changes
        out = out.strip()
        if not re.match(r"^(this paper|the present)", out.lower()):
            out = "The present paper discusses the following point: " + out[:1].lower() + out[1:]
            changes.insert(0, ("开头", "加上学术开头"))
        if "in conclusion" not in out.lower():
            if not out.endswith("."):
                out += "."
            out += " In conclusion, the wording above has been adjusted toward academic prose."
            changes.append(("结尾", "加上结论句"))
    else:
        raise ValueError(f"Unknown target register: {target}")

    out = _tidy(out)
    return {
        "source": original,
        "rewritten": out,
        "changes": changes,
        "target": target,
    }


def polish_with_deepseek(text: str, target: str, api_key: str | None = None) -> str:
    key = (api_key or os.getenv("DEEPSEEK_API_KEY", "")).strip()
    if not key:
        return "未配置 DEEPSEEK_API_KEY，已跳过 AI 润色。上面的规则改写仍然可用。"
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
                        f"You are a specialist in English register. Rewrite the user's text "
                        f"into {target} English. Keep the meaning. Do not explain. Output only the rewritten text."
                    ),
                },
                {"role": "user", "content": text[:4000]},
            ],
        )
        return resp.choices[0].message.content or ""
    except Exception as e:  # noqa: BLE001
        return f"AI 润色失败：{e}"
