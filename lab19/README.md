# LAB 19 · Dataset tính biểu thức, chấm bằng code

**Task.** Model nhận một biểu thức 3 số nguyên (2–30, phép `+ - *`, nhân trước), ví dụ `13 - 10 * 14`.
Model viết vài bước tính, rồi kết thúc bằng một dòng `ANSWER: <số nguyên>`. Đáp án đúng do code tính.

**Environment** ([env.py](env.py)): `reset(seed)` sinh biểu thức từ seed (cùng seed thì cùng task),
`ACTIONS = ("submit",)`, `step("submit", text)` ghi output vào state. Prompt có một ví dụ mẫu (đáp án 14).

## Verifier kiểm gì ([verifier.py](verifier.py))

PASS khi output có **đúng một** dòng `ANSWER:`, dòng đó là **dòng cuối**, giá trị là **số nguyên thuần**
(`^[+-]?\d+$`) và **bằng đáp án**. Output `None`, rỗng hoặc dài hơn 3000 ký tự thì FAIL.
Nếu chính verifier ném exception thì kết quả là FAIL. Mỗi FAIL đều kèm lý do.
Lời giải tham chiếu PASS trên cả 500 seed, nên không có task nào không giải được.

## Số liệu (tất cả tính lại bằng `python lab19/filter.py lab19/data/raw.jsonl lab19/data`)

Model `Qwen/Qwen2.5-0.5B-Instruct` (transformers, CPU, fp32), temperature 0.8, `max_new_tokens` 200,
seed 0–199, 4 lượt/task. Thời gian sinh 2320 giây trên i5-10300H.

| Tầng | Số |
|---|---|
| Lượt sinh | 800 (200 task × 4) |
| PASS | 171 (pass rate 0.214) |
| Giữ sau dedupe | **150**, trong file [data/kept.jsonl](data/kept.jsonl) |
| Bị loại | 650: thiếu dòng ANSWER 395 · sai đáp án 228 · trùng lặp 21 · ANSWER không phải số nguyên thuần 4 · ANSWER không ở dòng cuối 2 |
| Task có cả PASS lẫn FAIL | 110 · toàn FAIL 89 · toàn PASS 1 |

Kiểm thêm từng bước trên tập đã giữ ([process_check.py](process_check.py)): 255 bước dạng `a op b = c` được kiểm, 0 bước sai.

**Pilot** (seed 0–9 × 4 lượt, dữ liệu trong [data/pilot/](data/pilot/)): prompt chưa có ví dụ cho pass rate 1/40.
35 output thiếu dòng ANSWER (model viết `**39**` hoặc `\boxed{25}`). Thêm một ví dụ vào prompt thì pass rate lên 11/40 và 8/10 task có cả PASS lẫn FAIL.
Mình chọn **sửa prompt** chứ không nới verifier.

## Đã thử lừa verifier

**1. Test tay.** [test_verifier.py](test_verifier.py) có 17 ca:
hằng số sai, rỗng, `None`, quá dài, liệt kê nhiều đáp án (trên một dòng và trên nhiều dòng), spam 0–99,
số cuối trùng đáp án, `6*7`, `42.0`, chữ thường, `-42`, `420`. Chạy `python -m pytest lab19`: 30 passed.

**2. Trên dữ liệu thật.** Bản v1 chỉ kiểm "output có chứa đáp án". Trên 800 lượt, v1 cho PASS 270, v2 cho PASS 171, lệch nhau 99 lượt:
- **30 lượt v1 bị lừa:** đáp án chỉ xuất hiện ở bước trung gian, đáp án cuối thì sai.
  Ví dụ seed 7: `15 - 14 = 1 / 1 - 30 = -29 / -29 - -29 = 0 / ANSWER: 0`. v1 cho PASS vì có "-29"; v2 bắt được.
- **69 lượt v2 khắt khe:** số cuối cùng trong output bằng đáp án nhưng sai định dạng, ví dụ `Answer: 15`.
  Đây là cái giá phải trả: mất mẫu tốt để không lọt mẫu sai. Nếu chấp nhận cả `Answer:` viết thường thì thêm được 26 PASS.

**3. Đáp án nằm sẵn trong prompt.** Ví dụ mẫu trong prompt có đáp án 14, và đúng 1 task (seed 83) cũng có đáp án 14.
Không lượt nào của task này PASS, nên không có mẫu nào chép ví dụ lọt vào dataset.

## Vài mẫu bị loại (đủ trong [data/rejected.jsonl](data/rejected.jsonl))

| seed/run | Biểu thức = đáp án | Output (đoạn cuối) | Lý do |
|---|---|---|---|
| 0/0 | `16 * 27 * 7` = 3024 | `Answer: 27960` | thiếu dòng ANSWER |
| 7/0 | `15 - 14 - 30` = -29 | `... -29 - -29 = 0` / `ANSWER: 0` | sai đáp án |
| 9/1 | `13 - 10 * 14` = -127 | `ANSWER: **-168**` | không phải số nguyên thuần |
| 54/3 | `18 * 18 + 19` = 343 | `... This follows the rules of arithmetic...` | ANSWER không ở dòng cuối |
| 3/3 | `3 * 4 + 27` = 39 | `3 * 4 = 12` / `12 + 27 = 39` / `ANSWER: 39` | trùng lặp |

## Giới hạn

- Verifier chỉ kiểm **đáp số**. `process_check.py` chỉ kiểm được các bước viết đúng dạng `a op b = c`, còn bước viết bằng lời thì bỏ qua.
- Dataset hẹp: chỉ có 3 số, giá trị 2–30, không có ngoặc, không có phép chia, prompt tiếng Anh, chỉ một model.
- Chưa đo độ đa dạng. Kết quả 150/800 chỉ đúng với model và cấu hình này.
  Sampling trên CPU có đặt `torch.manual_seed`, nhưng chạy trên máy hoặc phiên bản thư viện khác có thể ra output khác, nên mọi output thô đều được lưu ở [data/raw.jsonl](data/raw.jsonl).
- Chưa có người chấm tay. AI assistant đã đọc 30 mẫu ngẫu nhiên và thấy phán quyết khớp 30/30, nhưng chỉ đọc 150 ký tự cuối mỗi mẫu.

## Chạy lại

```bash
pip install -r lab19/requirements.txt
python -m pytest lab19                                    # 30 test
python lab19/generate.py --seeds 0 200 --k 4 --max-new-tokens 200 --out lab19/data/raw.jsonl  # ~40 phút CPU
python lab19/filter.py lab19/data/raw.jsonl lab19/data    # ra kept / rejected / stats.json
python lab19/process_check.py lab19/data/kept.jsonl
```

Code được viết với sự hỗ trợ của AI coding assistant (Claude Code).
