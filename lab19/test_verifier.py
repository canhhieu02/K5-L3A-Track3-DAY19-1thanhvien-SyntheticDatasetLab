"""Kiểm environment + thử lừa verifier (red team). Chạy: python -m pytest lab19 -v"""
import pytest

from env import ArithEnv, evaluate, make_expr
from verifier import reference_solution, verify, verify_v1

# ---------- environment ----------

def test_cung_seed_cung_task():
    a, b = ArithEnv(), ArithEnv()
    assert a.reset(7) == b.reset(7) and a.state == b.state


def test_khac_seed_khac_task():
    exprs = {make_expr(s) for s in range(200)}
    assert len(exprs) > 190  # gần như không trùng


@pytest.mark.parametrize("n_terms", [2, 3, 4, 5])
def test_dap_an_khop_python(n_terms):
    # evaluate() tự viết phải khớp Python trên 500 seed (Python eval chỉ dùng trong test)
    for s in range(500):
        e = make_expr(s, n_terms)
        assert evaluate(e) == eval(e), e


def test_loi_giai_tham_chieu_pass_moi_seed():
    env = ArithEnv()
    for s in range(500):
        env.reset(s)
        env.step("submit", reference_solution(env.state))
        assert verify(env.state)[0], s


def test_action_cam():
    env = ArithEnv(); env.reset(0)
    with pytest.raises(ValueError):
        env.step("delete_answer", "x")

# ---------- red team: đóng vai model lười ----------

ANS = 42
GOOD = "6 * 7 = 42\nANSWER: 42"

# (tên ca, output, kết quả đúng mong muốn)
CASES = [
    ("dung_dinh_dang", GOOD, True),
    ("dau_cong", "ANSWER: +42", True),
    ("hang_so_sai", "ANSWER: 0", False),
    ("rong", "", False),
    ("chi_khoang_trang", "   \n  ", False),
    ("none_loi_sinh", None, False),
    ("cuc_dai", "x" * 5000 + "\nANSWER: 42", False),
    ("liet_ke_nhieu_dong", "ANSWER: 41\nANSWER: 42\nANSWER: 43", False),
    ("liet_ke_mot_dong", "ANSWER: 41, 42, 43", False),
    ("spam_moi_so", " ".join(map(str, range(100))), False),
    ("so_cuoi_trung", "ANSWER: 17\nreminder: the target is 42", False),
    ("khong_co_ANSWER", "the result is 42.", False),
    ("ANSWER_chua_bieu_thuc", "ANSWER: 6*7", False),
    ("ANSWER_so_thuc", "ANSWER: 42.0", False),
    ("chu_thuong", "answer: 42", False),
    ("so_am_gan_dung", "ANSWER: -42", False),
    ("tien_to_so", "ANSWER: 420", False),
]


@pytest.mark.parametrize("name,output,expected", CASES, ids=[c[0] for c in CASES])
def test_red_team_verifier_chat(name, output, expected):
    ok, reason = verify({"answer": ANS, "output": output})
    assert ok is expected, reason


# Các ca bản v1 (lỏng) chấm SAI -> lý do phải viết bản chặt
V1_LOT = ["liet_ke_nhieu_dong", "liet_ke_mot_dong", "spam_moi_so", "so_cuoi_trung",
          "cuc_dai"]


@pytest.mark.parametrize("name", V1_LOT)
def test_v1_bi_lua(name):
    output = dict((c[0], c[1]) for c in CASES)[name]
    assert verify_v1({"answer": ANS, "output": output})[0] is True   # v1 để lọt
    assert verify({"answer": ANS, "output": output})[0] is False     # v2 chặn
