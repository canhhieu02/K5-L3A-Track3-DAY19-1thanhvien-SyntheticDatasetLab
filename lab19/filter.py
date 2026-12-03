"""Chấm + lọc + dedupe + đếm số. Một lệnh tính lại toàn bộ số liệu trong README:

  python lab19/filter.py lab19/data/raw.jsonl lab19/data
"""
import collections
import json
import re
import sys

from env import EXAMPLE_ANSWER, ArithEnv
from verifier import verify, verify_v1


def reason_group(reason: str) -> str:
    return re.sub(r"\d+", "N", reason.split(":")[0])


def main(raw_path: str, out_dir: str):
    rows = [json.loads(l) for l in open(raw_path, encoding="utf-8")]
    kept, rejected, seen = [], [], set()
    reasons = collections.Counter()
    per_task = collections.defaultdict(list)
    v1_v2 = collections.Counter()
    v1_only_examples = []

    for r in rows:
        # dựng lại state từ seed -> không tin đáp án ghi trong file thô
        env = ArithEnv(n_terms=r["n_terms"], hi=r["hi"])
        env.reset(r["seed"])
        assert env.state["expr"] == r["expr"], f"lệch task ở seed {r['seed']}"
        env.step("submit", r["output"])
        ok, reason = verify(env.state)
        ok1, _ = verify_v1(env.state)
        v1_v2[f"v1={'PASS' if ok1 else 'FAIL'} v2={'PASS' if ok else 'FAIL'}"] += 1
        if ok1 and not ok:
            nums = re.findall(r"-?\d+", r["output"])
            # số cuối cùng trong output = đáp án -> v2 khắt khe về định dạng (mất mẫu tốt)
            # số cuối khác đáp án -> đáp án chỉ ở bước trung gian: v1 bị lừa
            kind = ("v1_leak_final_number_wrong" if not nums or int(nums[-1]) != r["answer"]
                    else "v2_strict_format_only")
            v1_v2[kind] += 1
            v1_only_examples.append({"seed": r["seed"], "run": r["run"], "kind": kind,
                                     "v2_reason": reason})
        per_task[r["seed"]].append(ok)
        r = {**r, "verdict": "PASS" if ok else "FAIL", "reason": reason}
        if not ok:
            reasons[reason_group(reason)] += 1
            rejected.append(r)
            continue
        key = (r["seed"], " ".join(r["output"].split()))  # cùng task + cùng nội dung
        if key in seen:
            r["reason"] = "trùng lặp (cùng task, cùng output)"
            reasons["trùng lặp"] += 1
            rejected.append(r)
            continue
        seen.add(key)
        kept.append(r)

    def dump(name, data):
        with open(f"{out_dir}/{name}", "w", encoding="utf-8") as f:
            for d in data:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")

    dump("kept.jsonl", kept)
    dump("rejected.jsonl", rejected)

    n_pass = sum(ok for v in per_task.values() for ok in v)
    stats = {
        "raw_file": raw_path,
        "model": sorted({r["model"] for r in rows}),
        "temperature": sorted({r["temperature"] for r in rows}),
        "n_terms": sorted({r["n_terms"] for r in rows}),
        "tasks": len(per_task),
        "k_per_task": sorted({len(v) for v in per_task.values()}),
        "generated": len(rows),
        "pass": n_pass,
        "pass_rate": round(n_pass / len(rows), 3),
        "kept_after_dedupe": len(kept),
        "rejected": len(rejected),
        "rejected_by_reason": dict(reasons.most_common()),
        "tasks_all_pass": sum(all(v) for v in per_task.values()),
        "tasks_all_fail": sum(not any(v) for v in per_task.values()),
        "tasks_mixed": sum(any(v) and not all(v) for v in per_task.values()),
        # bẫy "đáp án nằm sẵn trong prompt": chép đáp án ví dụ mẫu sẽ PASS ở các task này
        "tasks_answer_equals_prompt_example": sorted({r["seed"] for r in rows
                                                      if r["answer"] == EXAMPLE_ANSWER}),
        "hit_max_new_tokens":sum(r.get("hit_max_tokens", 0) for r in rows),
        "v1_vs_v2": dict(sorted(v1_v2.items())),
        "v1_pass_but_v2_fail_examples": v1_only_examples[:10],
    }
    assert stats["kept_after_dedupe"] + stats["rejected"] == stats["generated"]
    with open(f"{out_dir}/stats.json", "w", encoding="utf-8") as f:
        json.dump(stats, f, ensure_ascii=False, indent=2)
    print(json.dumps({k: v for k, v in stats.items() if k != "v1_pass_but_v2_fail_examples"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")  # console Windows mặc định cp1252
    main(sys.argv[1], sys.argv[2])
