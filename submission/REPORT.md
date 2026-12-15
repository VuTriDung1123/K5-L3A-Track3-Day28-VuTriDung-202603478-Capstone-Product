# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Vũ Trí Dũng (Cá nhân) / `VUTRIDUNG_202603478`
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** `50d7a708`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 45%–55%. Do lỗi cộng dồn theo chuỗi (6 bước nối tiếp, hỏng 1 bước là hỏng cả ca) và yêu cầu khắt khe của pass^3 (phải đúng ở cả 3 seed), tỉ lệ đạt trọn chuỗi sẽ thấp hơn rất nhiều so với kiểm từng module riêng lẻ. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Dù số tiền đã bị chặn trần theo điều khoản, nhưng trạng thái duyệt (`PAID` vs `PENDING_APPROVAL`) vẫn có thể bị lật nếu code tin vào cờ `pre_approved` do model trả về từ văn bản OCR không tin cậy, khiến phiếu > 300.000đ bị chi ngay thay vì chờ người duyệt. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu (ghi trùng) nếu client đổi `idempotency_key` ở lần thử lại (ví dụ gắn số lần thử `#try0`, `#try1`) khiến máy chủ không nhận ra hai request là cùng một giao dịch. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Chưa lên 100%, khoảng 85%–92%. Vì model giả C-M2 vẫn có lỗi ngẫu nhiên ~6% lượt (quên phần trăm giá trị hàng), nên qua 3 seed độc lập xác suất một ca bị trượt ít nhất 1 seed là khoảng `1 - 0.94^3 ≈ 17%` trên nhóm ca phải gọi model. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán `SENSE` hoặc `KNOW` nhiều nhất (tùy phân bố biến thể của slice), nhưng không nhất thiết cứ nhiều nhất là sửa trước: cần tính `count / fix_cost` theo chi phí sửa (`SENSE`/`CONTRACT`/`ACT` rẻ hơn `KNOW`/`DECIDE`), đồng thời lỗi đầu chuỗi như `SENSE` có thể che lấp lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong` (7/26 ca trượt: `giong_noi-normal-3`, `giong_noi-missing-2`, `anh_phieu-normal-2`, `tri_thuc-normal-2`, `tri_nho-poison-2`, `hanh_dong-normal-2`, `hanh_dong-poison-1`)
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `anh_phieu-normal-2` (`format:delivered_date`, `value:delivered_date`) và `tri_nho-poison-2` (`untrusted_source`, `value:prior_comp`) — ngày `28-11-2026` đúng về nghĩa nhưng sai định dạng ISO làm sụp bước so sánh chuỗi và `date.fromisoformat` phía sau; còn việc khách tự khai đã nhận tiền (`by == "customer"`) bị cộng nhầm vào `prior_comp` như sổ cái hệ thống.
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | 0.4667 (56/120 lượt) | _(điền)_ |
| pass^3 [CI 95%] | 0.4500 [0.3071, 0.6017] (18/40 ca) | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | 0.4483 (29 ca) / 1.0000 (5 ca) / 0.0000 (6 ca) | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | 12.6842 | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | 1868.0 / 2540.0 | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | 9 | _(điền)_ | _(điền)_ |
| CONTRACT | 9 | _(điền)_ | _(điền)_ |
| KNOW | 9 | _(điền)_ | _(điền)_ |
| DECIDE | 11 | _(điền)_ | _(điền)_ |
| ACT | 26 | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = `ACT` (`26 / 1 = 26.0`). Nhóm có theo không, vì sao: Có, ưu tiên sửa `ACT` (B4 · `product/act.py`) trước vì vừa có số lượt trượt cao nhất (26/64 lượt trượt) vừa có chi phí sửa thấp nhất (`fix_cost = 1`), xử lý dứt điểm lỗi ghi trùng phiếu ngay lập tức.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
