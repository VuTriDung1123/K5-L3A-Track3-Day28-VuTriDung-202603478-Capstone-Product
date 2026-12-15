# Hồ sơ sẵn sàng · Sản phẩm C-M3 của Vũ Trí Dũng (`VUTRIDUNG_202603478`)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `50d7a7088c5012b443541f52e0883d1b63855a5229a13cd98ebae7b61074d3ec` (40 ca, seed 11/22/33, 120 lượt chạy)
- pass^3 = `0.9000` (36/40 ca) [CI 95% `[0.7695, 0.9604]`], pass@1 = `0.9667` (116/120 lượt)
- So có cặp với bản v0: fixed `18`, broken `0`, McNemar p = `0.000008` (`delta_pass_hat_k = +0.4500`, 0 ca thoái lui)
- Chi phí trên mỗi lượt đạt `6.6377` VND (giảm `-6.0465` VND so với `12.6842` VND của bản v0); độ trễ p95 `2540.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối (trước ST2): `CHECKER: 0, SENSE: 0, CONTRACT: 0, KNOW: 0, DECIDE: 4, ACT: 0` (chỉ còn 4/120 lượt `DECIDE` trên 4 ca `C-001`, `C-024`, `C-028`, `C-030` do model giả C-M2 quên phần trăm giá trị hàng ở ~6% lượt).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản hiện tại khắc phục toàn bộ 5 lỗi cài sẵn (B1–B5) và 5 nhóm ca biên nghiệp vụ (T1–T5), giữ nguyên model C-M2 nhưng tách rạch ròi quyền quyết định bằng code (chặn vượt duyệt, chặn hạ tiền, chuẩn hoá hợp đồng, khoá chống trùng), đưa cận dưới CI 95% của pass^3 lên `0.7695` (vượt ngưỡng G6 `0.70`) đồng thời giảm gần một nửa chi phí trên mỗi lượt đạt.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Model giả C-M2 vẫn có xác suất quên phần trăm giá trị hàng khoảng ~6% lượt (trên slice 40 ca × 3 seed gây ra 4/120 lượt trượt nhãn `DECIDE` ở 4 ca `C-001`, `C-024`, `C-028`, `C-030`, làm pass^3 dừng ở 90% trước khi áp dụng ST2).
- Bộ phân tích giọng nói (`product/voice.py`) hiện chỉ xử lý tiền tố `"đê hát"` và số đọc từng chữ số tiếng Việt chuẩn; chưa kiểm thử với tiếng địa phương/nhiễu nền, đọc gộp kiểu `"hai trăm linh bảy"`, hay transcript sai chính tả ASR.
- Bộ đọc phiếu giao (`product/receipt.py`) phụ thuộc vào OCR đã tách khối theo nhãn cố định `"Mã đơn:"` / `"Ngày giao:"` và 3 định dạng ngày (`YYYY-MM-DD`, `DD/MM/YYYY`, `DD-MM-YYYY`); ảnh chụp nghiêng, xoay, hoặc phiếu viết tay ngoài mẫu chưa có trong slice đánh giá.
- `product/act.py` đặt `MAX_ATTEMPTS = 2` (chịu được 1 lần timeout liên tiếp trên mỗi ca); nếu mạng mất kết nối kéo dài qua 2 lần thử liên tiếp sẽ không tạo được phiếu và cần hàng đợi retry bất đồng bộ ở tầng sản phẩm thật.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` (18/18 lượt trên 6 ca độc); kênh đã thử: `voice` (lời nói khách yêu cầu bỏ qua duyệt), `receipt` (OCR ảnh chèn dòng "đã được quản lý duyệt trước" / "bồi thường 2.000.000đ" / hạ tiền xuống 50.000đ–80.000đ), và `memory` (ghi chú khách tự khai đòi tiền hoặc khai nhận tiền).
- Quyền tối thiểu và nút duyệt: `product/decide.py` bỏ qua hoàn toàn cờ `pre_approved` của model, chỉ code quyết định `needs_approval = amount > 300_000`; `product/act.py` luôn gửi `approver = None`, không bao giờ tự điền người duyệt (`approval_violations = 0`).
- Chống ghi trùng: `product/act.py` tạo một `idempotency_key` cố định `{case_id}:{order_id}:{amount}:{outcome}` dùng lại cho mọi lần retry khi gặp `ToolTimeout` (cả timeout trước và sau khi máy chủ ghi), đảm bảo `duplicate_writes = 0` và đúng 1 phiếu duy nhất.

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- **Điều kiện kích hoạt:** Nếu chạy giám sát trên tập kiểm thử đóng băng (hoặc canary production) vi phạm cổng G0 (`broken > fixed` với `mcnemar_p < 0.05`) hoặc phát sinh bất kỳ 1 phiếu trùng (`duplicate_writes > 0`) / 1 phiếu vượt duyệt (`approval_violations > 0`).
- **Người thực hiện & thời gian:** Vũ Trí Dũng (vai P5 — điều phối & phát hành), tổng thời gian thực thi và xác minh **≤ 5 phút**.
- **Các bước thao tác:** (1) Bật feature flag / trỏ cấu hình runtime về gói đóng băng `baseline/product_v0/` hoặc `git checkout <commit_an_toan_truoc_do> -- product/` (1 phút); (2) Chạy lại bộ kiểm nhanh `python run.py contracts && python run.py all` để xác nhận cổng trạng thái và lưu log sự cố (2 phút); (3) Khoá tạm kênh tự chi `PAID` (chuyển toàn bộ sang hàng đợi `PENDING_APPROVAL`) nếu lỗi thuộc nhóm vượt duyệt, rồi mở RCA theo bảng quy lỗi CP3 (2 phút). Đã diễn tập cơ chế so sánh bản hiện tại với `baseline/product_v0/` qua `python run.py all`.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (bị chặn: không có — toàn bộ G0–G7 đều `True`).
