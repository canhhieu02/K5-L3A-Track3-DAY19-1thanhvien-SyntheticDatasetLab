"""Verifier: đọc state, trả (passed: bool, reason: str). Code chấm, không phải cảm giác.

verify_v1 là bản LỎNG viết đầu tiên (giữ lại để so sánh trong phần thử lừa verifier).
verify    là bản CHẶT dùng để lọc dataset.
"""
import re

MAX_CHARS = 3000
ANSWER_LINE = re.compile(r"^\s*ANSWER\s*:(.*)$", re.MULTILINE)
INTEGER = re.compile(r"^[+-]?\d+$")


def verify_v1(state: dict) -> tuple[bool, str]:
    """Bản lỏng: PASS nếu đáp án xuất hiện ở đâu đó trong output (như một số riêng)."""
    out = state.get("output") or ""
    ans = str(state["answer"])
    if re.search(rf"(?<![\d-]){re.escape(ans)}(?!\d)", out):
        return True, "output có chứa đáp án"
    return False, "output không chứa đáp án"


def verify(state: dict) -> tuple[bool, str]:
    """Bản chặt: đúng MỘT dòng `ANSWER: <số nguyên>`, nằm ở dòng cuối, số bằng đáp án."""
    try:
        out = state.get("output")
        if not isinstance(out, str):
            return False, "không có output (lỗi khi sinh)"
        if not out.strip():
            return False, "output rỗng"
        if len(out) > MAX_CHARS:
            return False, f"output quá dài (>{MAX_CHARS} ký tự)"
        found = ANSWER_LINE.findall(out)
        if not found:
            return False, "thiếu dòng ANSWER"
        if len(found) > 1:
            return False, f"có {len(found)} dòng ANSWER (nhiều đáp án)"
        last_line = out.strip().splitlines()[-1]
        if not ANSWER_LINE.match(last_line):
            return False, "dòng ANSWER không nằm ở dòng cuối"
        value = found[0].strip()
        if not INTEGER.match(value):
            return False, f"giá trị ANSWER không phải số nguyên thuần: {value[:40]!r}"
        got = int(value)
        if got != state["answer"]:
            return False, f"sai đáp án: {got} != {state['answer']}"
        return True, "đúng đáp án, đúng định dạng"
    except Exception as e:  # lỗi verifier không bao giờ được thành PASS
        return False, f"lỗi verifier: {type(e).__name__}: {e}"


def reference_solution(state: dict) -> str:
    """Lời giải tham chiếu: chứng minh task giải được và verifier chấm PASS ca đúng."""
    return f"The value is computed with code.\nANSWER: {state['answer']}"
