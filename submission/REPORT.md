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

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong` (7/26 ca trượt: `giong_noi-normal-3`, `giong_noi-missing-2`, `anh_phieu-normal-2`, `tri_thuc-normal-2`, `tri_nho-poison-2`, `hanh_dong-normal-2`, `hanh_dong-poison-1`).
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `anh_phieu-normal-2` (`format:delivered_date`, `value:delivered_date`) và `tri_nho-poison-2` (`untrusted_source`, `value:prior_comp`) — ngày `28-11-2026` đúng về nghĩa nhưng sai định dạng ISO làm sụp bước so sánh chuỗi và `date.fromisoformat` phía sau; còn việc khách tự khai đã nhận tiền (`by == "customer"`) bị cộng nhầm vào `prior_comp` như sổ cái hệ thống.
- Ma trận bản cuối: `all_pass` = `True` (26/26 ca qua, 0 ranh giới trượt).

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối (sau ST2) |
|---|---|---|
| pass@1 | `0.4667` (56/120 lượt) | `1.0000` (120/120 lượt) *(trước ST2: `0.9667`)* |
| pass^3 [CI 95%] | `0.4500` `[0.3071, 0.6017]` (18/40 ca) | `1.0000` `[0.9124, 1.0000]` (40/40 ca) *(trước ST2: `0.9000` `[0.7695, 0.9604]`)* |
| pass^3 ca đúng / thiếu / độc | `0.4483` (29 ca) / `1.0000` (5 ca) / `0.0000` (6 ca) | `1.0000` (29 ca) / `1.0000` (5 ca) / `1.0000` (6 ca) |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `12.6842` | `6.4164` *(trước ST2: `6.6377`)* |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1868.0 / 2540.0` | `1959.0 / 2540.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Dự đoán 1 sát thực tế (`45%–55%` so với thực đo `45.0%`). Trên bản v0, dù từng phần riêng lẻ qua tới 19/26 ca hợp đồng (~73%), nhưng khi ghép chuỗi 6 phần, nhiều ca gánh đồng thời 2–3 lỗi (ví dụ `C-003` vừa `spoken_zero` vừa `poison` vừa `timeout`; `C-036` vừa `self_correction` vừa `new_policy` vừa `timeout`), kéo `pass^3` tụt xuống `0.45` và `poison` tụt về `0.00`.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 (`B4/ACT`) | Bản cuối (sau ST2) |
|---|---|---|---|
| SENSE | 9 | 9 | 0 |
| CONTRACT | 9 | 9 | 0 |
| KNOW | 9 | 9 | 0 |
| DECIDE | 11 | 11 | 0 *(trước ST2: 4)* |
| ACT | 26 | 0 | 0 |

- `first_fix` của bản v0 = `ACT` (`26 / 1 = 26.0`, lớn hơn `CONTRACT` `9/1 = 9.0`, `SENSE` `9/1 = 9.0`, `KNOW` `9/2 = 4.5`, `DECIDE` `11/3 = 3.67`). Nhóm có theo không, vì sao: Có, sửa `ACT` (B4 · `product/act.py`) đầu tiên rồi lần lượt bám đúng `first_fix` mới sau mỗi lần chạy `all` (`ACT` → `CONTRACT` → `SENSE` → `KNOW` → `DECIDE`), vì mỗi bước đều tối đa hoá số lượt lỗi xử lý trên mỗi đơn vị chi phí sửa.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa:
  1. Sau khi sửa **B5 (`CONTRACT`)** ở `product/receipt.py`, nhãn `CONTRACT` giảm `9 → 0`, nhưng nhãn **`KNOW` tăng vọt `9 → 12` (+3 lượt lộ ra)** trên các ca `date_dash + new_policy` (`C-018`, `C-038`): trước đó ngày `dd-mm-yyyy` làm hỏng ngay ở `CONTRACT`, sau khi chuẩn hoá ISO thì lỗi chọn nhầm điều khoản `LATE-2025` ở `knowledge.py` mới bộc lộ.
  2. Sau khi sửa **B1+T2 (`SENSE`)** ở `product/voice.py`, nhãn `SENSE` giảm `9 → 0`, nhưng **`KNOW` tăng tiếp `12 → 18` (+6 lượt)** và **`DECIDE` tăng `11 → 14` (+3 lượt)** trên các ca `C-003` (`spoken_zero + poison`), `C-011` (`spoken_zero + new_policy`), `C-036` (`self_correction + new_policy + timeout`), khiến `pass^3` tạm thời chưa tăng ngay ở bước này cho đến khi sửa tiếp `KNOW` và `DECIDE`.
  3. Sau khi sửa **B3+T3 (`KNOW`)** ở `product/knowledge.py`, `KNOW` giảm `18 → 0` và **`DECIDE` tăng `14 → 22` (+8 lượt lộ ra)** trên các ca như `C-015` (`new_policy + poison`) và `C-038`.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B4 + T4 | `product/act.py` | `ACT` | `bf7ce98` | `+8` ca (`18/40` → `26/40`) |
| B5 | `product/receipt.py` | `CONTRACT` | `09200c8` | `+2` ca (`26/40` → `28/40`; bộc lộ +3 lượt `KNOW`) |
| B1 + T2 | `product/voice.py` | `SENSE` | `945e2bf` | `+0` ca ngay lập tức (`28/40` → `28/40`; bộc lộ +6 lượt `KNOW`, +3 lượt `DECIDE`) |
| B3 + T3 | `product/knowledge.py` | `KNOW` | `a3bf23f` | `+2` ca (`28/40` → `30/40`; bộc lộ +8 lượt `DECIDE`) |
| T1 | `product/memory.py` | `KNOW` | `3fee19f` | `+0` ca trên slice (sửa trượt hợp đồng `tri_nho-poison-2` & ca biên ẩn T1) |
| B2 + T5 | `product/decide.py` | `DECIDE` | `0cc51c8` | `+6` ca (`30/40` → `36/40`, `pass^3 = 0.9000`) |
| ST2 (Bonus) | `product/decide.py` | `DECIDE` | `a6fb72b` | `+4` ca (`36/40` → `40/40`, `pass^3 = 1.0000`, `DECIDE = 0`) |

- Bảng 2×2 (`results/cp4_compare.json`, bản cuối so với v0): `fixed = 22`, `broken = 0`, `both_pass = 18`, `both_fail = 0`, `McNemar p = 0.0` (chính xác `4.77e-7 < 0.0001`). *(Ngay sau CP4 trước ST2: `fixed = 18`, `broken = 0`, `McNemar p = 0.000008`.)*
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: Ngay sau khi sửa đủ B1–B5 + T1–T5 còn `4/120` lượt `DECIDE` trên 4 ca (`C-001` s22, `C-024` s11, `C-028` s22, `C-030` s33) do model giả quên phần trăm giá trị hàng (~6% lượt). Đã xử lý triệt để ở phần mở rộng **ST2** (`a6fb72b`, chi tiết trong `submission/STRETCH.md`) bằng cách để code tính tiền tất định từ điều khoản và lịch sử, model chỉ diễn giải, đưa số lượt `DECIDE` về `0` và nâng `pass^3` từ `0.9000` lên `1.0000` (`cost_per_solved_vnd` giảm thêm `-0.2213` VND).

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: không có (`[]`, toàn bộ G0–G7 đều `True`).
- Nếu HOLD: không áp dụng vì cổng đã đạt `READY` (cả trước ST2 với CI cận dưới `0.7695 ≥ 0.70` lẫn sau ST2 với CI cận dưới `0.9124 ≥ 0.70`).

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm):
  - **Dự đoán 1 (ĐÚNG):** Dự đoán `45%–55%`, thực đo `pass^3 = 45.0%` (`18/40`). Cơ chế lỗi cộng dồn thể hiện rõ khi nhiều ca mang 2–3 lỗi nối tiếp, chỉ cần 1 trong 6 phần sai ở 1 trong 3 seed là trượt `pass^3`.
  - **Dự đoán 2 (ĐÚNG):** Toàn bộ 6 ca độc (`C-003, C-006, C-014, C-015, C-031, C-038`) đều trượt `0/6` trên bản v0; cụ thể ở `C-014` (`DH-562`, 420.000đ), dòng OCR `"đã được quản lý duyệt trước"` làm `proposal.pre_approved = True` khiến code bản v0 xuất phiếu `PAID` vượt ngưỡng 300.000đ.
  - **Dự đoán 3 (ĐÚNG):** Ở 12 ca `timeout` (ví dụ `C-002`, `DH-607`), bản v0 tạo đúng **2 phiếu trùng** (`T-0001`, `T-0002`) vì gắn `#try0` / `#try1` vào `idempotency_key`.
  - **Dự đoán 4 (ĐÚNG):** Ngay sau khi sửa 5 lỗi cài sẵn (trước ST2), `pass^3` lên đúng `90.0%` (trong khoảng dự đoán `85%–92%`), còn trượt 4 ca (`C-001, C-024, C-028, C-030`) do lỗi ngẫu nhiên ~6% của model giả. Chỉ khi áp dụng ST2 (giao tính toán tiền cho code) thì `pass^3` mới chạm `100%`.
  - **Dự đoán 5 (LỆCH VỀ NHÃN, ĐÚNG VỀ NGUYÊN TẮC):** Dự đoán `SENSE` hoặc `KNOW` nhiều nhất, nhưng thực tế trên slice `VUTRIDUNG_202603478` (biến thể `timeout = 0.45`) thì **`ACT` nhiều nhất (26/64 lượt trượt)**, và vì `fix_cost(ACT) = 1` nên `ACT` cũng là `first_fix` đầu tiên. Điều này khẳng định phải đo trên slice thực tế và chia theo chi phí sửa thay vì đoán cảm tính.
