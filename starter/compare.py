"""CP4 · So có cặp trước và sau khi sửa, trên CÙNG manifest (Video L3, N20, N23)."""
from __future__ import annotations

import math
from math import comb


def paired_table(before: dict[str, bool], after: dict[str, bool]) -> dict[str, int]:
    """Bảng 2×2 theo case (pass^k). Chỉ xét case có ở cả hai bên.

    Khoá: both_pass, both_fail, fixed (trượt -> đạt), broken (đạt -> trượt).
    """
    common = before.keys() & after.keys()
    return {
        "both_pass": sum(1 for k in common if before[k] and after[k]),
        "both_fail": sum(1 for k in common if not before[k] and not after[k]),
        "fixed": sum(1 for k in common if not before[k] and after[k]),
        "broken": sum(1 for k in common if before[k] and not after[k]),
    }


def mcnemar_exact_p(fixed: int, broken: int) -> float:
    """p-value hai phía của kiểm định McNemar chính xác (nhị thức, p = 0,5). Không có cặp lệch -> 1.0."""
    n = fixed + broken
    if n == 0:
        return 1.0
    k = min(fixed, broken)
    tail = sum(comb(n, i) for i in range(k + 1)) * (0.5 ** n)
    return min(1.0, 2.0 * tail)


def same_manifest(sha_before: str, sha_after: str, frozen_sha: str) -> bool:
    """Luật "không dời cột gôn": cả hai lần chạy dùng đúng manifest đã đóng băng."""
    a, b, f = sha_before.strip(), sha_after.strip(), frozen_sha.strip()
    return bool(f) and a == b == f


def compare_runs(before: dict, after: dict, sha_before: str, sha_after: str, frozen_sha: str) -> dict:
    """before/after: kết quả summarize_runs. Trả bảng so sánh cho results/cp4_compare.json."""
    b_map = before["case_pass_hat_k"]
    a_map = after["case_pass_hat_k"]
    paired = paired_table(b_map, a_map)
    p_val = round(mcnemar_exact_p(paired["fixed"], paired["broken"]), 6)
    delta_phk = round(after["pass_hat_k"] - before["pass_hat_k"], 4)

    c_before = before["cost_per_solved_vnd"]
    c_after = after["cost_per_solved_vnd"]
    if math.isinf(c_before) or math.isinf(c_after):
        delta_cost = c_after - c_before
    else:
        delta_cost = round(c_after - c_before, 4)

    regressed = sorted(k for k in (b_map.keys() & a_map.keys()) if b_map[k] and not a_map[k])

    return {
        "same_manifest": same_manifest(sha_before, sha_after, frozen_sha),
        "paired": paired,
        "mcnemar_p": p_val,
        "delta_pass_hat_k": delta_phk,
        "delta_cost_per_solved_vnd": delta_cost,
        "regressed_cases": regressed,
    }
