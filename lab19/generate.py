"""Sinh dữ liệu: chạy model trong environment k lượt mỗi task, lưu MỌI output thô (kể cả lỗi).

Ví dụ:
  python lab19/generate.py --seeds 0 100 --k 4 --out lab19/data/raw.jsonl
Model mở, chạy local trên CPU bằng Hugging Face transformers (miễn phí).
"""
import argparse
import json
import os
import time

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

from env import ArithEnv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="Qwen/Qwen2.5-0.5B-Instruct")
    ap.add_argument("--n-terms", type=int, default=3)
    ap.add_argument("--hi", type=int, default=30)
    ap.add_argument("--seeds", type=int, nargs=2, default=[0, 10], metavar=("START", "END"))
    ap.add_argument("--k", type=int, default=4, help="số lượt mỗi task")
    ap.add_argument("--temperature", type=float, default=0.8)
    ap.add_argument("--max-new-tokens", type=int, default=320)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    torch.set_num_threads(os.cpu_count())
    tok = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForCausalLM.from_pretrained(args.model, dtype=torch.float32)
    model.eval()

    env = ArithEnv(n_terms=args.n_terms, hi=args.hi)
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    t_all = time.time()
    with open(args.out, "w", encoding="utf-8") as f:
        for seed in range(*args.seeds):
            obs = env.reset(seed)
            msgs = [{"role": "user", "content": obs["prompt"]}]
            text = tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = tok(text, return_tensors="pt")
            torch.manual_seed(seed)  # cố định sampling theo seed (CPU)
            t0 = time.time()
            try:
                with torch.no_grad():
                    gen = model.generate(
                        **inputs, do_sample=True, temperature=args.temperature, top_p=1.0,
                        max_new_tokens=args.max_new_tokens, num_return_sequences=args.k,
                        pad_token_id=tok.eos_token_id)
                n_in = inputs["input_ids"].shape[1]
                outs = [tok.decode(g[n_in:], skip_special_tokens=True) for g in gen]
                truncated = [int((g[n_in:] != tok.eos_token_id).all()) for g in gen]
                err = None
            except Exception as e:  # lỗi sinh -> vẫn lưu, verifier sẽ FAIL
                outs, truncated, err = [None] * args.k, [0] * args.k, repr(e)
            dt = time.time() - t0
            for run, (o, tr) in enumerate(zip(outs, truncated)):
                f.write(json.dumps({
                    "seed": seed, "run": run, "expr": env.state["expr"],
                    "answer": env.state["answer"], "prompt": obs["prompt"], "output": o,
                    "hit_max_tokens": tr, "error": err, "model": args.model,
                    "temperature": args.temperature, "n_terms": args.n_terms, "hi": args.hi,
                    "max_new_tokens": args.max_new_tokens, "gen_seconds_task": round(dt, 2),
                }, ensure_ascii=False) + "\n")
            f.flush()
            print(f"seed {seed}: {dt:.1f}s", flush=True)
    print(f"done in {time.time() - t_all:.0f}s -> {args.out}")


if __name__ == "__main__":
    main()
