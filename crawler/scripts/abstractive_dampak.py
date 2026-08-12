#!/usr/bin/env python3
"""
Abstractive summarization for `dampak` using Hugging Face transformers.

Usage examples:
  python3 crawler/scripts/abstractive_dampak.py crawler/arsip/2025/01/detik_bencana.csv
  python3 crawler/scripts/abstractive_dampak.py crawler/arsip/2025/01/detik_bencana.csv --model csebuetnlp/mT5_multilingual_XLSum --device 0
  python3 crawler/scripts/abstractive_dampak.py crawler/arsip/2025/01/detik_bencana.csv --device -1

Default model: csebuetnlp/mT5_multilingual_XLSum (fine-tuned multilingual summarization).
"""
import argparse
import csv
import re
import sys
from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer


def clean_text(text: str) -> str:
    text = text or ""
    text = text.replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def chunk_text(text: str, size: int = 1200):
    words = text.split()
    current = []
    current_len = 0
    for word in words:
        if current and current_len + len(word) + 1 > size:
            yield " ".join(current)
            current = [word]
            current_len = len(word)
        else:
            current.append(word)
            current_len += len(word) + 1
    if current:
        yield " ".join(current)


def build_summarizer(model: str, device: int):
    if device == -1:
        device_map = "cpu"
    else:
        device_map = f"cuda:{device}" if torch.cuda.is_available() and 0 <= device < torch.cuda.device_count() else "cpu"

    tokenizer = AutoTokenizer.from_pretrained(model)
    model_obj = AutoModelForSeq2SeqLM.from_pretrained(model)
    model_obj.to(device_map)
    return tokenizer, model_obj, device_map


def summarize_with_model(tokenizer, model_obj, text: str, max_length: int, min_length: int, model_name: str = "") -> str:
    text = clean_text(text)
    if not text:
        return ""

    prompt = text
    lowered = (model_name or "").lower()
    if "mt5" in lowered or "xlsum" in lowered or "mbart" in lowered:
        prompt = f"summarize: {text}"

    inputs = tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
    inputs = {k: v.to(model_obj.device) for k, v in inputs.items()}

    output = model_obj.generate(
        **inputs,
        max_new_tokens=max_length,
        min_length=min_length,
        num_beams=4,
        early_stopping=True,
        do_sample=False,
    )
    summary = tokenizer.decode(output[0], skip_special_tokens=True)
    summary = summary.replace("<extra_id_0>", "").replace("<extra_id_1>", "")
    return summary.strip()


def summarize_text(tokenizer, model_obj, text: str, chunk_size: int, max_length: int, min_length: int, model_name: str = "") -> str:
    text = clean_text(text)
    if not text:
        return ""

    if len(text) <= chunk_size:
        try:
            return summarize_with_model(tokenizer, model_obj, text, max_length=max_length, min_length=min_length, model_name=model_name)
        except Exception:
            return text[: max_length]

    chunk_summaries = []
    for chunk in chunk_text(text, size=chunk_size):
        try:
            summary = summarize_with_model(tokenizer, model_obj, chunk, max_length=max_length, min_length=min_length, model_name=model_name)
        except Exception:
            summary = chunk[:max_length]
        if summary:
            chunk_summaries.append(summary)

    combined = " ".join(chunk_summaries).strip()
    if not combined:
        return text[:max_length]

    if len(combined) <= chunk_size:
        return combined

    try:
        return summarize_with_model(tokenizer, model_obj, combined, max_length=max_length, min_length=min_length, model_name=model_name)
    except Exception:
        return combined[:max_length]


def build_text_from_row(row: dict) -> str:
    parts = [
        row.get("judul") or "",
        row.get("deskripsi") or "",
        row.get("isi_teks") or "",
        row.get("content") or "",
        row.get("konten") or "",
    ]
    return " ".join(clean_text(p) for p in parts if p and p.strip())


def process_file(path: Path, model: str, device: int, chunk_size: int, max_length: int, min_length: int):
    out = path.with_name(path.stem + "_dampak_abstractive" + path.suffix)

    if device == -1:
        actual_device = -1
    elif torch.cuda.is_available() and 0 <= device < torch.cuda.device_count():
        actual_device = device
    else:
        actual_device = -1

    tokenizer, model_obj, _ = build_summarizer(model, actual_device)

    with path.open(encoding="utf-8", newline="") as inf, out.open("w", encoding="utf-8", newline="") as outf:
        reader = csv.DictReader(inf)
        fields = reader.fieldnames[:] if reader.fieldnames else []
        if "dampak" not in fields:
            fields.append("dampak")

        writer = csv.DictWriter(outf, fieldnames=fields)
        writer.writeheader()

        for row in reader:
            text = build_text_from_row(row)
            dampak = summarize_text(tokenizer, model_obj, text, chunk_size=chunk_size, max_length=max_length, min_length=min_length, model_name=model)
            row["dampak"] = dampak
            writer.writerow({key: row.get(key, "") for key in fields})

    return out


def main():
    parser = argparse.ArgumentParser(description="Generate abstractive dampak summary for CSV rows using Hugging Face summarization model.")
    parser.add_argument("input", help="Input CSV path")
    parser.add_argument("--model", default="csebuetnlp/mT5_multilingual_XLSum", help="HF summarization model name")
    parser.add_argument("--device", type=int, default=-1, help="GPU index (0,1,...); use -1 for CPU")
    parser.add_argument("--chunk", type=int, default=1200, help="Chunk size in characters")
    parser.add_argument("--max", type=int, default=128, help="Maximum generated summary length")
    parser.add_argument("--min", type=int, default=30, help="Minimum generated summary length")
    args = parser.parse_args()

    file_path = Path(args.input)
    if not file_path.exists():
        print("File not found:", file_path)
        sys.exit(2)

    result_path = process_file(
        file_path,
        model=args.model,
        device=args.device,
        chunk_size=args.chunk,
        max_length=args.max,
        min_length=args.min,
    )
    print("Wrote:", result_path)


if __name__ == "__main__":
    main()
