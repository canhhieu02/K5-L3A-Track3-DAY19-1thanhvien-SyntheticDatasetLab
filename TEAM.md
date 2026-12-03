# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `1thanhvien`
- Lớp: `L3A`
- Nơi nộp (repo, notebook hoặc thư mục; hình thức tự do, miễn người khác mở ra và hiểu được): thư mục [`lab19/`](lab19/) trong repo này, đọc [`lab19/README.md`](lab19/README.md) trước
- Task nhóm chọn: tính giá trị biểu thức số nguyên 3 số (`+ - *`), trả lời bằng dòng `ANSWER: <số>`; verifier so với đáp án do code tính

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Nguyễn Cảnh Hiếu | 2A202603667 | Environment, Verifier, Dataset và README |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## NguyenCanhHieu-2A202603667

### Phần việc phụ trách

Nhóm chỉ có một thành viên nên tôi làm cả hai phần. Phần 1 (environment, verifier) gồm `lab19/env.py`, `lab19/verifier.py`, `lab19/test_verifier.py`. Phần 2 (sinh, chấm, lọc) gồm `lab19/generate.py`, `lab19/filter.py`, `lab19/process_check.py`, `lab19/data/`, `lab19/README.md`.

### Đóng góp cụ thể

**Task và environment.** Model tính một biểu thức 3 số nguyên (2–30, phép `+ - *`, nhân trước) và kết thúc bằng dòng `ANSWER: <số nguyên>`.
`reset(seed)` sinh task bằng RNG riêng theo seed, nên cùng seed thì cùng task. Đáp án do hàm `evaluate()` tự viết tính ra, không dùng `eval`; hàm này đã được đối chiếu với Python trên 500 seed × 4 mức độ dài.

**Verifier kiểm gì.** Output phải có đúng một dòng `ANSWER:`, dòng đó phải là dòng cuối, giá trị phải là số nguyên thuần và bằng đáp án.
Output rỗng, `None` hoặc dài hơn 3000 ký tự đều FAIL. Lỗi của chính verifier cũng tính là FAIL. Lời giải tham chiếu PASS trên cả 500 seed.

**Ca đã thử lừa.**
- 17 ca thử tay trong `test_verifier.py`: hằng số, rỗng, quá dài, liệt kê nhiều đáp án, spam 0–99, số cuối trùng đáp án, `42.0`, `6*7`, v.v.
- Trên dữ liệu thật, bản v1 ("output có chứa đáp án") bị lừa ở **30/800** lượt. Ở các lượt đó đáp án chỉ xuất hiện ở bước trung gian, còn đáp án cuối thì sai.
  Ví dụ seed 7: `1 - 30 = -29 / -29 - -29 = 0 / ANSWER: 0`. Bản v2 vá lỗi này bằng cách chỉ đọc dòng ANSWER ở cuối.
- Cái giá của v2: 69 lượt có số cuối đúng nhưng sai định dạng (ví dụ `Answer: 15`) bị loại oan.
- Đáp án trong ví dụ mẫu của prompt (14) trùng với đúng 1 task (seed 83). Task này không có lượt nào PASS.

**Dataset.**
- Pilot 10 task × 4 lượt: pass rate chỉ 1/40, vì model không viết dòng ANSWER. Thêm một ví dụ vào prompt thì lên 11/40, verifier giữ nguyên.
- Bản chính: sinh 800 lượt (200 task × 4) với Qwen2.5-0.5B-Instruct (CPU, temperature 0.8). Có 171 PASS (0.214), **giữ 150** sau dedupe.
- Loại 650: thiếu dòng ANSWER 395, sai đáp án 228, trùng lặp 21, không phải số nguyên thuần 4, ANSWER không ở dòng cuối 2.
- 110 task có cả PASS lẫn FAIL. Kiểm thêm từng bước trên tập đã giữ: 255 bước, 0 bước sai.

**AI coding assistant.** Tôi có dùng Claude Code để hỗ trợ viết code. Ghi chú này cũng có trong `lab19/README.md`.

### Bằng chứng

- File: `lab19/` (code, `data/raw.jsonl`, `data/kept.jsonl`, `data/rejected.jsonl`, `data/stats.json`, `data/pilot/`).
- Tính lại số sinh / giữ / loại: `python lab19/filter.py lab19/data/raw.jsonl lab19/data`, kết quả lưu ở `lab19/data/stats.json`.
- Test: `python -m pytest lab19` cho 30 passed. Kiểm từng bước: `python lab19/process_check.py lab19/data/kept.jsonl`.
- Mã commit: `1226049` (code, dataset, README, TEAM.md).
- Tình trạng phần chưa làm: chưa có người chấm tay. Mới có AI assistant đọc 30 mẫu ngẫu nhiên, và chỉ đọc đoạn cuối mỗi output. Điều này đã ghi trong README.
