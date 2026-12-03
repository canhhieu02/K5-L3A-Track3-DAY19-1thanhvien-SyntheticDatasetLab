"""Kiểm thêm (process check) trên dataset đã giữ: mọi bước dạng "a op b = c" có tính đúng không.

  python lab19/process_check.py lab19/data/kept.jsonl

Chỉ kiểm được bước viết đúng dạng đơn giản; bước viết bằng lời thì bỏ qua (giới hạn).
"""
import json
import re
import sys

# một đoạn (giữa đầu dòng / ':' / ',') phải TRỌN VẸN là "a op b = c"
SEG = re.compile(r"\s*(-?\d+)\s*([-+*×x])\s*(-?\d+)\s*=\s*(-?\d+)\s*[.]?\s*")


def main(path):
    rows = [json.loads(l) for l in open(path, encoding="utf-8")]
    bad, checked = [], 0
    for r in rows:
        for line in r["output"].splitlines():
            for seg in re.split(r"[:,]", line):
                m = SEG.fullmatch(seg)
                if not m:
                    continue
                a, op, b, c = int(m[1]), m[2], int(m[3]), int(m[4])
                checked += 1
                v = a + b if op == "+" else a - b if op == "-" else a * b
                if v != c:
                    bad.append((r["seed"], r["run"], f"{a} {op} {b} = {c} (đúng là {v})"))
    ids = {(s, k) for s, k, _ in bad}
    print(f"số bước kiểm được: {checked}; bước sai: {len(bad)}; "
          f"mẫu có bước sai: {len(ids)}/{len(rows)}")
    for x in bad[:10]:
        print(x)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1])
