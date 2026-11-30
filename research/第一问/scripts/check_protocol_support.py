"""Check training-only support for a predefined Q1 evaluation protocol; fit no model.

AI-assisted implementation: OpenAI Codex, 2026-11-20. Record the actual UI
model/version in the team's AI-use report; this script cannot identify it.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "第一问"
CONFIG = BASE / "配置/状态与评价协议_v1.json"
cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
src = ROOT / cfg["data"]["processed_split_directory"] / "train_hand_observations.parquet"
df = pd.read_parquet(src)
assert set(df["split"]) == {"train"}
assert set(df["representative_index"]) == {0}
assert not df.duplicated(["episode_uuid", "hand", "timestamp_s"]).any()
out = BASE / "audit"
out.mkdir(parents=True, exist_ok=True)
f = cfg["forecast"]
horizons = f["primary_horizons_s"] + f["exploratory_horizons_s"]
rows, counts, scale_rows = [], [], []

for (episode, hand), group in df.groupby(["episode_uuid", "hand"], sort=True):
    g = group.sort_values("timestamp_s").reset_index(drop=True)
    t = g.timestamp_s.to_numpy(float)
    xyz = g[cfg["data"]["input_position_columns"]].to_numpy(float)
    finite = np.isfinite(xyz).all(axis=1)
    good = g.reference_candidate.to_numpy(bool)
    bad = g.is_bad_source.to_numpy(bool)
    known = g.quality_known.to_numpy(bool)
    gap = g.gap_before.to_numpy(bool)
    dt = float(np.median(np.diff(t)))
    assert dt > 0
    # Local median period is used for matching only, never to resample positions.
    late_limit = f["maximum_target_lateness_local_median_periods"] * dt
    eps = f["numeric_time_tolerance_s"]
    block = np.cumsum(gap)
    bad_prefix = np.r_[0, np.cumsum(bad)]
    nongood_prefix = np.r_[0, np.cumsum(~good)]
    context = dict(dataset=g.dataset.iloc[0], episode_uuid=episode,
                   environment_id=g.environment_id.iloc[0], hand=hand)

    # Training-only dimensional scale, with equal weight for record-hand medians.
    jj = np.searchsorted(t, t + 0.2 - eps)
    ii = np.flatnonzero(jj < len(t))
    jj = jj[ii]
    mask = (good[ii] & good[jj] & (block[ii] == block[jj])
            & (t[jj] - t[ii] <= 0.2 + late_limit))
    distances = np.linalg.norm(xyz[jj[mask]] - xyz[ii[mask]], axis=1)
    if len(distances):
        scale_rows.append({**context, "median_displacement_0p2s": float(np.median(distances)),
                           "qualified_pairs": len(distances)})

    # Restart anchor and warm-up schedules at a real time discontinuity.
    origins = []
    for b in np.unique(block):
        inds = np.flatnonzero(block == b)
        start, stop = inds[0], inds[-1]
        grid = np.arange(t[start] + f["warmup_s"], t[stop] + eps, f["origin_stride_s"])
        candidates = np.unique(np.searchsorted(t, grid - eps))
        for i in candidates:
            if i > stop or not finite[i]:
                continue
            left = max(start, int(np.searchsorted(t, t[i] - f["history_summary_window_s"] - eps)))
            if int(finite[left:i+1].sum()) >= f["minimum_history_samples"]:
                origins.append((int(i), int(left)))
    for h in horizons:
        per = {**context, "horizon_s": h, "candidate_origins": len(origins),
               "time_matched": 0, "qualified_targets": 0, "bad_targets": 0,
               "quality_label_pairs": 0, "quality_positive_targets": 0,
               "qualified_targets_after_bad_history": 0, "all_good_path_targets": 0,
               "no_target_or_break": 0}
        for i, left in origins:
            j = int(np.searchsorted(t, t[i] + h - eps))
            if j >= len(t) or t[j] - t[i] > h + late_limit or block[j] != block[i]:
                per["no_target_or_break"] += 1
                continue
            per["time_matched"] += 1
            history_bad = bool(bad_prefix[i+1] - bad_prefix[left])
            all_good = bool(nongood_prefix[j+1] - nongood_prefix[i] == 0)
            quality_pair = bool(known[i] and known[j])
            if quality_pair:
                per["quality_label_pairs"] += 1
                per["quality_positive_targets"] += int(bad[j])
            per["bad_targets"] += int(bad[j])
            per["qualified_targets"] += int(good[j])
            per["qualified_targets_after_bad_history"] += int(good[j] and history_bad)
            per["all_good_path_targets"] += int(all_good)
            rows.append({**context, "horizon_s": h, "origin_row": i, "target_row": j,
                         "origin_frame_index": int(g.frame_index.iloc[i]),
                         "target_frame_index": int(g.frame_index.iloc[j]),
                         "origin_time_s": float(t[i]), "target_time_s": float(t[j]),
                         "actual_lead_s": float(t[j]-t[i]),
                         "target_reference_candidate": bool(good[j]),
                         "origin_bad": bool(bad[i]), "target_bad": bool(bad[j]),
                         "quality_label_pair": quality_pair,
                         "history_bad_within_0p5s": history_bad,
                         "all_good_path": all_good,
                         "access_role": "offline_evaluator_only"})
        assert per["time_matched"] + per["no_target_or_break"] == len(origins)
        counts.append(per)

manifest = pd.DataFrame(rows)
record_counts = pd.DataFrame(counts)
scale_records = pd.DataFrame(scale_rows)
assert manifest.actual_lead_s.gt(0).all()
assert not manifest.duplicated(["episode_uuid", "hand", "horizon_s", "origin_row"]).any()
assert np.isfinite(scale_records.median_displacement_0p2s).all()
scales = scale_records.groupby("dataset").median_displacement_0p2s.median().to_dict()
assert all(value > 0 for value in scales.values()), "Scale is zero: protocol revision required."
assert set(scales) == set(df.dataset)
manifest.to_parquet(out / "train_forecast_window_manifest.parquet", index=False, compression="zstd")
record_counts.to_csv(out / "train_support_by_record_hand.csv", index=False, encoding="utf-8-sig")
scale_records.to_csv(out / "train_scale_by_record_hand.csv", index=False, encoding="utf-8-sig")
numeric = [c for c in record_counts if c not in ["dataset", "episode_uuid", "environment_id", "hand", "horizon_s"]]
summary = record_counts.groupby(["dataset", "horizon_s"])[numeric].sum().reset_index()
summary.to_csv(out / "train_support_by_source.csv", index=False, encoding="utf-8-sig")
report = {
    "protocol_version": cfg["protocol_version"],
    "config_sha256": hashlib.sha256(CONFIG.read_bytes()).hexdigest(),
    "input_sha256": hashlib.sha256(src.read_bytes()).hexdigest(),
    "input_split": "train", "records": int(df.episode_uuid.nunique()),
    "environments": int(df.environment_id.nunique()),
    "hand_observations": len(df), "all_origin_positions_finite": bool(np.isfinite(df[cfg["data"]["input_position_columns"]]).all().all()),
    "source_length_scales_train_only": scales,
    "models_fitted": False, "validation_trajectories_read": False, "test_trajectories_read": False,
    "manifest_contains_future_evaluation_labels": True,
    "manifest_allowed_as_online_model_input": False,
    "support_by_source": summary.to_dict("records")
}
(out / "protocol_support_summary.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({k:v for k,v in report.items() if k != "support_by_source"}, ensure_ascii=False, indent=2))
print(summary.to_string(index=False))
