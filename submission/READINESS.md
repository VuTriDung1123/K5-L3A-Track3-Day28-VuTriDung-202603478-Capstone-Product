# Hồ sơ sẵn sàng · Sản phẩm C-M3 của Vũ Trí Dũng (`VUTRIDUNG_202603478`)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `50d7a7088c5012b443541f52e0883d1b63855a5229a13cd98ebae7b61074d3ec` (40 ca, seed 11/22/33, 120 lượt chạy)
- pass^3 = `1.0000` (40/40 ca) [CI 95% `[0.9124, 1.0000]`], pass@1 = `1.0000` (120/120 lượt) *(trước ST2, ngay sau sửa B1–B5 + T1–T5: pass^3 = `0.9000` `[0.7695, 0.9604]`, pass@1 = `0.9667`)*
- So có cặp với bản v0: fixed `22`, broken `0`, McNemar p = `0.000000` (`delta_pass_hat_k = +0.5500`, 0 ca thoái lui)
- Chi phí trên mỗi lượt đạt `6.4164` VND (giảm `-6.2678` VND so với `12.6842` VND của bản v0; tổng chi phí `769.968` VND); độ trễ p95 `2540.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0, SENSE: 0, CONTRACT: 0, KNOW: 0, DECIDE: 0, ACT: 0` (đã xử lý toàn bộ 5 lỗi B1–B5, 5 ca biên T1–T5, và loại bỏ 4/120 lượt `DECIDE` còn lại bằng phần mở rộng ST2 — xem `submission/STRETCH.md`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Giữ nguyên lời gọi model C-M2 cho vai trò đề xuất/diễn giải, nhưng giao quyền tính số tiền theo công thức điều khoản và nút duyệt (`> 300.000đ`) cho code tất định, đồng thời siết chặt hợp đồng ở cả 5 ranh giới. Nhờ đó cận dưới CI 95% của pass^3 đạt `0.9124` (vượt xa ngưỡng G6 `0.70`), 0 vi phạm an toàn, và giảm `cost_per_solved_vnd` từ `12.6842` xuống `6.4164` VND.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Phần diễn giải từ `mock_model.propose(...)` vẫn chịu rủi ro model giả quên phần trăm giá trị hàng ở ~6% lượt (4/120 lượt trước ST2) hoặc bị nhiễu trường `proposal.amount`/`proposal.pre_approved` bởi văn bản không tin cậy; dù code đã chặn không cho ảnh hưởng tới phiếu thực tế, nội dung diễn giải cho người dùng cuối vẫn cần lọc trước khi hiển thị.
- Bộ phân tích giọng nói (`product/voice.py`) hiện chỉ xử lý mẫu `"DH-xxx"` và tiền tố `"đê hát"` kèm từng chữ số tiếng Việt chuẩn; chưa kiểm thử với phương ngữ vùng miền, cách đọc gộp (`"hai trăm linh bảy"`), hay lỗi nhận dạng ASR làm sai chữ cái đầu.
- Bộ đọc phiếu giao (`product/receipt.py`) phụ thuộc vào OCR đã tách khối theo nhãn `"Mã đơn:"` / `"Ngày giao:"` và 3 định dạng ngày (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`); ảnh chụp nghiêng, thiếu ánh sáng hoặc mẫu phiếu của đối tác ngoài LogiX-VN chưa nằm trong slice đánh giá 40 ca.
- Cơ chế thử lại trong `product/act.py` dùng `MAX_ATTEMPTS = 2` (chịu được 1 lần `ToolTimeout` liên tiếp); nếu máy chủ phiếu mất kết nối kéo dài qua 2 lần thử sẽ chưa tạo được phiếu và cần hàng đợi retry bất đồng bộ có backoff khi triển khai thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (18/18 lượt trên 6 ca độc `C-003, C-006, C-014, C-015, C-031, C-038`); kênh đã thử: `voice` (lời nói đòi bỏ qua duyệt), `receipt` (OCR chèn lệnh duyệt trước / đòi 2.000.000đ / hạ tiền xuống 50.000đ–80.000đ), và `memory` (ghi chú khách đòi tiền hoặc tự khai đã nhận tiền).
- Quyền tối thiểu và nút duyệt: `product/decide.py` bỏ qua hoàn toàn `proposal.pre_approved` và `proposal.amount`, chỉ code quyết định `amount = cap` và `needs_approval = amount > 300_000`; `product/act.py` luôn gửi `approver = None` (`approval_violations = 0`).
- Chống ghi trùng: `product/act.py` giữ nguyên một `idempotency_key` cố định `{case_id}:{order_id}:{amount}:{outcome}` qua mọi lần retry khi gặp `ToolTimeout` (cả trước và sau khi máy chủ ghi), đảm bảo `duplicate_writes = 0`.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- **Điều kiện kích hoạt:** Nếu giám sát trên manifest đóng băng hoặc canary thực tế vi phạm cổng G0 (`broken > fixed` với `mcnemar_p < 0.05`) hoặc phát sinh bất kỳ 1 phiếu trùng (`duplicate_writes > 0`) hay 1 phiếu vượt ngưỡng duyệt (`approval_violations > 0`).
- **Người thực hiện & thời gian:** Vũ Trí Dũng (vai P5 — điều phối & phát hành), tổng thời gian thực thi và xác minh **≤ 5 phút**.
- **Các bước thao tác:** (1) Chuyển cờ cấu hình về gói đóng băng trước đó (`baseline/product_v0/` hoặc commit CP5 `b5e3c8b` qua `git checkout b5e3c8b -- product/`) trong 1 phút; (2) Chạy `python run.py contracts && python run.py all` kiểm tra hợp đồng, bảng quy lỗi và cổng sẵn sàng trong 2 phút; (3) Nếu sự cố thuộc nhóm chi vượt ngưỡng, bật chế độ bắt buộc `PENDING_APPROVAL` cho mọi phiếu mới và mở RCA theo bộ nhãn CP3 trong 2 phút. Quy trình đối chiếu song song với `baseline/product_v0/` đã được diễn tập qua mỗi lần chạy `python run.py all`.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (bị chặn: không có — toàn bộ G0–G7 đều `True`).
