import re
from statistics import mean
from typing import Dict, List

HOOK_WORDS = [
    "como", "por que", "porque", "nunca", "ninguém", "segredo", "erro", "cuidado",
    "descobri", "descoberta", "incrível", "absurdo", "verdade", "atenção", "olha",
    "wait", "why", "how", "never", "secret", "mistake", "crazy", "truth",
]
QUESTION_RE = re.compile(r"\?")
EMPHASIS_WORDS = set("não nunca jamais sempre segredo erro cuidado incrível absurdo atenção".split())


def score_window(segments: List[Dict], start: float, end: float) -> Dict:
    inside = [s for s in segments if s["end"] > start and s["start"] < end]
    if not inside:
        return {"score": 0.0, "reason": "Sem fala suficiente.", "text": ""}
    text = " ".join(s["text"] for s in inside).strip()
    words = re.findall(r"\b[\wÀ-ÿ']+\b", text.lower())
    density = len(words) / max(end - start, 1)
    hooks = sum(w in HOOK_WORDS for w in words)
    questions = len(QUESTION_RE.findall(text))
    emphasis = sum(w in EMPHASIS_WORDS for w in words)
    sentence_starts = sum(1 for s in inside if s["text"].strip())

    raw = 35 + min(hooks * 6, 24) + min(questions * 4, 12) + min(emphasis * 2, 10) + min(density * 1.8, 15)
    score = max(0, min(100, raw))
    reasons = []
    if hooks: reasons.append("gancho forte")
    if questions: reasons.append("perguntas que geram curiosidade")
    if emphasis: reasons.append("palavras de impacto")
    if density > 2.2: reasons.append("fala dinâmica")
    reason = ", ".join(reasons) if reasons else "bom trecho para corte"
    return {"score": score, "reason": reason, "text": text, "start": start, "end": end, "density": density, "segments": inside}


def rank_clips(segments: List[Dict], total_duration: float, min_len: int, max_len: int, limit: int) -> List[Dict]:
    stride = max(5, min_len // 4)
    candidates = []
    t = 0.0
    while t + min_len <= total_duration:
        lengths = [min_len, min(max_len, min_len + 10), max_len]
        for length in lengths:
            if t + length <= total_duration:
                candidates.append(score_window(segments, t, t + length))
        t += stride
    candidates.sort(key=lambda x: x["score"], reverse=True)

    selected = []
    for item in candidates:
        if all(item["end"] <= s["start"] or item["start"] >= s["end"] for s in selected):
            selected.append(item)
        if len(selected) >= limit:
            break
    return selected
