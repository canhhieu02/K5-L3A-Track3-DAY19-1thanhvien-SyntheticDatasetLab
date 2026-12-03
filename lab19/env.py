"""Environment: tính giá trị một biểu thức số nguyên (+, -, *), trả lời bằng dòng `ANSWER: <số>`.

Bốn phần của environment (theo guide LAB 19):
  reset(seed)   -> tạo task và state đầu; cùng seed + cùng độ khó -> cùng task
  ACTIONS       -> model chỉ có một hành động: nộp một đoạn văn bản
  step(...)     -> ghi output của model vào state
  verify(state) -> nằm ở verifier.py (PASS/FAIL + lý do)
"""
import random

ACTIONS = ("submit",)

# Pilot 1 (prompt không có ví dụ): 35/40 output thiếu dòng ANSWER -> thêm một ví dụ mẫu.
EXAMPLE_ANSWER = 14  # đáp án của ví dụ; filter.py đếm task có đáp án trùng số này
PROMPT_TEMPLATE = (
    "Compute the value of an integer expression. Multiplication is done before "
    "addition and subtraction. Show short steps in plain text (no LaTeX, no bold), "
    "then finish with one line in the form ANSWER: <integer>\n\n"
    "Example:\n"
    "Expression: 2 + 3 * 4\n"
    "3 * 4 = 12\n"
    "2 + 12 = 14\n"
    "ANSWER: 14\n\n"
    "Expression: {expr}\n"
)


def make_expr(seed: int, n_terms: int = 3, lo: int = 2, hi: int = 30) -> str:
    """Sinh biểu thức có n_terms số, dùng RNG riêng theo seed (không đụng RNG toàn cục)."""
    rng = random.Random(f"lab19-{seed}-{n_terms}-{lo}-{hi}")
    nums = [rng.randint(lo, hi) for _ in range(n_terms)]
    ops = [rng.choice("+-*") for _ in range(n_terms - 1)]
    parts = [str(nums[0])]
    for op, n in zip(ops, nums[1:]):
        parts += [op, str(n)]
    return " ".join(parts)


def evaluate(expr: str) -> int:
    """Tính đáp án bằng code (không dùng eval): nhân trước, cộng/trừ sau."""
    tokens = expr.split()
    # gom các cụm nhân
    terms, signs = [int(tokens[0])], []
    for op, tok in zip(tokens[1::2], tokens[2::2]):
        n = int(tok)
        if op == "*":
            terms[-1] *= n
        else:
            signs.append(op)
            terms.append(n)
    total = terms[0]
    for op, t in zip(signs, terms[1:]):
        total = total + t if op == "+" else total - t
    return total


class ArithEnv:
    def __init__(self, n_terms: int = 3, lo: int = 2, hi: int = 30):
        self.n_terms, self.lo, self.hi = n_terms, lo, hi
        self.state = None

    def reset(self, seed: int) -> dict:
        expr = make_expr(seed, self.n_terms, self.lo, self.hi)
        self.state = {
            "seed": seed,
            "expr": expr,
            "answer": evaluate(expr),  # đáp án do code tính
            "output": None,            # chưa có câu trả lời
        }
        return {"prompt": PROMPT_TEMPLATE.format(expr=expr)}

    def step(self, action: str, text) -> dict:
        if action not in ACTIONS:
            raise ValueError(f"action không hợp lệ: {action}")
        self.state["output"] = text
        return {"done": True}
