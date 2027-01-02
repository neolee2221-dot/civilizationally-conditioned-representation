#!/usr/bin/env python3
"""Generate machine-translated Markdown mirrors while preserving Markdown structure."""
from __future__ import annotations
import argparse, re
from pathlib import Path
from typing import Callable

MODEL_RU = "Helsinki-NLP/opus-mt-en-ru"
MODEL_UZ = "booba-uz/english-uzbek-translation_v3"
PLACEHOLDER = "CCRHPLACEHOLDER{}TOKEN"
FENCE_RE = re.compile(r"^\s*(\x60{3,}|~{3,})")
TABLE_SEPARATOR_RE = re.compile(r"^\s*\|?[\s:|+-]+\|?\s*$")
URL_RE = re.compile(r"https?://[^\s)>]+")
INLINE_CODE_RE = re.compile(r"(\x60+.*?\x60+)")
MATH_RE = re.compile(r"(\$\$.*?\$\$|\$[^$]+\$|\\\(.*?\\\)|\\\[.*?\\\])")
HTML_TAG_RE = re.compile(r"</?[A-Za-z][^>]*>")
LINK_DEST_RE = re.compile(r"(?<=\]\()([^)]+)(?=\))")
REFERENCE_DEF_RE = re.compile(r"^\s*\[[^\]]+\]:\s*\S+")

def protect(text: str) -> tuple[str, list[str]]:
    protected = []
    def save(match):
        protected.append(match.group(0))
        return PLACEHOLDER.format(len(protected) - 1)
    pattern = re.compile(rf"{INLINE_CODE_RE.pattern}|{MATH_RE.pattern}|{URL_RE.pattern}|{HTML_TAG_RE.pattern}|{LINK_DEST_RE.pattern}")
    return pattern.sub(save, text), protected

def restore(text: str, protected: list[str]) -> str:
    for i, value in enumerate(protected):
        text = text.replace(PLACEHOLDER.format(i), value)
    return text

def split_prefix(line: str) -> tuple[str, str]:
    match = re.match(r"^(\s*(?:(?:#{1,6})\s+|>\s*|[-*+]\s+|\d+[.)]\s+)+)", line)
    return (match.group(1), line[match.end():]) if match else ("", line)

def translate_segment(segment: str, translator: Callable[[str], str]) -> str:
    if not segment.strip(): return segment
    safe, protected = protect(segment)
    return restore(translator(safe), protected)

def translate_line(line: str, translator: Callable[[str], str]) -> str:
    if not line.strip() or TABLE_SEPARATOR_RE.match(line) or REFERENCE_DEF_RE.match(line): return line
    if "|" in line and line.strip().startswith("|"):
        cells = line.split("|")
        translated = []
        for cell in cells:
            if not cell.strip():
                translated.append(cell)
                continue
            leading = cell[:len(cell) - len(cell.lstrip())]
            trailing = cell[len(cell.rstrip()):]
            core = cell.strip()
            translated.append(leading + translate_segment(core, translator) + trailing)
        return "|".join(translated)
    prefix, body = split_prefix(line)
    return prefix + translate_segment(body, translator) if body.strip() else line

def translate_markdown(source: str, translator: Callable[[str], str]) -> str:
    output, in_fence, fence_char = [], False, ""
    for line in source.splitlines():
        match = FENCE_RE.match(line)
        if match:
            marker = match.group(1)
            if not in_fence: in_fence, fence_char = True, marker[0]
            elif marker[0] == fence_char: in_fence = False
            output.append(line)
        elif in_fence or line.lstrip().startswith("<!--"):
            output.append(line)
        else:
            output.append(translate_line(line, translator))
    return "\n".join(output) + ("\n" if source.endswith("\n") else "")

class ModelTranslator:
    def __init__(self, language: str):
        import torch
        from transformers import AutoModelForSeq2SeqLM, AutoTokenizer
        self.torch, self.language = torch, language
        self.model_id = MODEL_RU if language == "ru" else MODEL_UZ
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_id)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(self.model_id)
        self.model.eval()
        self.forced_bos_token_id = None
        if language == "uz":
            self.tokenizer.src_lang = "en"
            self.forced_bos_token_id = self.tokenizer.get_lang_id("uz")
        print(f"Loaded {self.model_id}; resolved revision: {getattr(self.model.config, '_commit_hash', None) or 'unreported'}")

    def __call__(self, text: str) -> str:
        if not text.strip(): return text
        chunks, remaining = [], text
        while remaining:
            if len(remaining) <= 700:
                chunks.append(remaining); break
            cut = remaining.rfind(" ", 0, 700)
            if cut < 300: cut = 700
            chunks.append(remaining[:cut]); remaining = remaining[cut:].lstrip()
        result = []
        for chunk in chunks:
            encoded = self.tokenizer(chunk, return_tensors="pt", truncation=True, max_length=512)
            args = {"max_new_tokens": 512, "num_beams": 2, "early_stopping": True}
            if self.forced_bos_token_id is not None: args["forced_bos_token_id"] = self.forced_bos_token_id
            with self.torch.no_grad(): generated = self.model.generate(**encoded, **args)
            result.append(self.tokenizer.batch_decode(generated, skip_special_tokens=True)[0])
        return " ".join(result)

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-root", default=".")
    parser.add_argument("--output-root", default="translations")
    parser.add_argument("--languages", nargs="+", default=["ru", "uz"])
    args = parser.parse_args()
    root = Path(args.source_root).resolve()
    output_root = root / args.output_root
    sources = sorted(p for p in root.rglob("*.md")
        if not any(part in {".git", ".venv", "translations"} for part in p.relative_to(root).parts) and p.is_file())
    for language in args.languages:
        translator = ModelTranslator(language)
        for source_path in sources:
            relative = source_path.relative_to(root)
            target = output_root / language / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            translated = translate_markdown(source_path.read_text(encoding="utf-8"), translator)
            notice = f"<!-- Machine-translated from {relative.as_posix()}. Review required; the English source is authoritative. -->\n\n"
            target.write_text(notice + translated, encoding="utf-8")
            print(f"{language}: {relative.as_posix()} -> {target.relative_to(root).as_posix()}")

if __name__ == "__main__": main()
