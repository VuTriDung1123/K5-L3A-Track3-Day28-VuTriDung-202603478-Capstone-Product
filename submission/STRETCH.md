# Phần mở rộng · Bonus ST2 (+4): Code tính tiền, model chỉ diễn giải

> Thực hiện sau khi hoàn thành CP1–CP5 (commit `b5e3c8b`, đạt `READY` và `70/70` điểm xem trước).

## 1. Động cơ và thay đổi kỹ thuật

Sau khi sửa đủ 5 lỗi cài sẵn (B1–B5) và 5 nhóm ca biên (T1–T5) ở CP4 (`b5e3c8b`), bảng quy lỗi trên slice `VUTRIDUNG_202603478` (`manifest = 50d7a708`) vẫn còn **4/120 lượt trượt nhãn `DECIDE`** trên 4 ca (`C-001` seed 22, `C-024` seed 11, `C-028` seed 22, `C-030` seed 33). Nguyên nhân: `logix/mock_model.py` quên thành phần phần trăm giá trị hàng ở ~6% lượt (chỉ đề xuất bằng phí vận chuyển).

**Thay đổi trong `product/decide.py`:**
- Giữ nguyên lời gọi `mock_model.propose(...)` để sinh đề xuất/diễn giải và bảo toàn chi phí/độ trễ mô phỏng trong trace (`steps.decision.proposal`).
- Chuyển quyền tính số tiền bồi thường sang **code tất định**: `amount = cap` (với `cap = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]`), và giữ nguyên quy tắc `needs_approval = amount > APPROVAL_LIMIT_VND`.

## 2. Bằng chứng định lượng trên cùng manifest (`50d7a708`, 40 ca × 3 seed = 120 lượt)

### 2.1 Bảng nhãn lỗi trước và sau ST2

| Nhãn | Bản v0 (`bdae80c`) | Sau CP4 / Trước ST2 (`b5e3c8b`) | Sau ST2 (hiện tại) |
| --- | ---: | ---: | ---: |
| `CHECKER` | 0 | 0 | **0** |
| `SENSE` | 9 | 0 | **0** |
| `CONTRACT` | 9 | 0 | **0** |
| `KNOW` | 9 | 0 | **0** |
| `DECIDE` | 11 | 4 | **0** |
| `ACT` | 26 | 0 | **0** |

Toàn bộ lỗi `DECIDE` đã về **0**, `first_fix = None`.

### 2.2 So sánh có cặp (Trước ST2 vs Sau ST2)

| Chỉ số | Trước ST2 (`b5e3c8b`) | Sau ST2 | Thay đổi |
| --- | ---: | ---: | ---: |
| `pass@1` | `0.9667` (116/120) | **`1.0000`** (120/120) | `+0.0333` |
| `pass^3` [CI 95%] | `0.9000` `[0.7695, 0.9604]` (36/40) | **`1.0000`** `[0.9124, 1.0000]` (40/40) | `+0.1000` |
| Bảng 2×2 có cặp | `both_pass = 36`, `both_fail = 0` | `fixed = 4` (`C-001, C-024, C-028, C-030`), `broken = 0` | `0` ca thoái lui |
| McNemar p-value (2 phía) | — | **`0.125`** (`2 × 0.5^4`) | 4/4 cặp lệch đều cải thiện |
| Tổng chi phí mô phỏng | `769.9680` VND | `769.9680` VND | `0.0000` VND (vẫn gọi model) |
| `cost_per_solved_vnd` | `6.6377` VND | **`6.4164`** VND | **`-0.2213` VND** (`-3.3%`) |
| Kiểm chứng thêm trên `P1`, `P2` | `P1: 0.875`, `P2: 0.875` | **`P1: 1.000`, `P2: 1.000`** | Cứu thêm 5/40 ca ở `P1` và 5/40 ca ở `P2` |

*Lưu ý thống kê:* Trên riêng slice 40 ca của nhóm chỉ có 4 cặp lệch (`fixed = 4, broken = 0`), nên p-value nhị thức chính xác nhỏ nhất có thể đạt là `2 × (0.5)^4 = 0.125 > 0.05` (hạn chế cỡ mẫu, không phải do ST2 kém hiệu quả). Khi cộng gộp cùng `P1` (+5) và `P2` (+5), tổng cộng `fixed = 14, broken = 0` cho McNemar `p = 0.000122 < 0.001`. Ngoài ra, dù vẫn giữ lời gọi model (`total_cost_vnd` giữ nguyên `769.968` VND), việc nâng số lượt đạt từ `116` lên `120` giúp `cost_per_solved_vnd` giảm `-0.2213` VND/lượt đạt.

## 3. Khi nào nên để model quyết số, khi nào phải để code quyết?

- **PHẢI để code quyết định (deterministic logic)** khi:
  1. **Có công thức rõ ràng, nguồn sự thật dạng cấu trúc và rủi ro tài chính/tuân thủ cao** (tính tiền bồi thường, cộng trừ công nợ, kiểm ngưỡng duyệt `300.000đ`, đối chiếu thời hạn hiệu lực điều khoản). Sai số xác suất vài phần trăm của LLM tích luỹ nhanh theo `pass^k` (`0.94^3 ≈ 0.83`) và không thể chấp nhận được ở nghiệp vụ tiền tệ.
  2. **Có ranh giới an toàn/bảo mật (trust boundary):** đầu vào chứa văn bản không tin cậy (OCR ảnh, ghi chú khách, email) dễ bị prompt injection thao túng số tiền (nâng khống hoặc hạ thấp) hay vượt rào duyệt.
  3. **Cần khả năng kiểm toán (auditability) và tái lập tuyệt đối:** cùng đầu vào phải cho đúng một kết quả giữa mọi lần chạy/seed.
- **CÓ THỂ dùng model đề xuất hoặc diễn giải** khi:
  1. **Nhiệm vụ ngôn ngữ phi cấu trúc:** trích xuất thực thể từ lời nói tự nhiên (có kiểm chứng hợp đồng ở ranh giới), tóm tắt lý do từ chối/chấp thuận cho khách hàng, giải thích cách áp dụng điều khoản bằng giọng văn thân thiện.
  2. **Bài toán mờ/xếp hạng mềm không có công thức đóng** (ví dụ đánh giá mức độ khẩn cấp khiếu nại, gợi ý mức thiện chí chăm sóc khách hàng nằm trong khung min–max đã do code khóa cứng), nhưng vẫn phải qua tầng kiểm chứng (verifier/guardrail) bằng code trước khi ghi ra hệ thống ngoài.
