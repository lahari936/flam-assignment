"""Every Part B number, derived from model_spec.md (constants below) and bench_log.csv.

Usage: python partB/calc.py [--gpu-gb 24] [--kv-bytes 2] [--mem-util 0.92] [--seq-len 4096]
"""
import argparse
import csv
from pathlib import Path

LAYERS, KV_HEADS, HEAD_DIM, PARAMS, OVERHEAD = 28, 8, 128, 4.2e9, 1.6e9


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gpu-gb", type=float, default=24, help="decimal GB")
    ap.add_argument("--mem-util", type=float, default=0.92)
    ap.add_argument("--kv-bytes", type=float, default=2, help="bytes per KV element (fp16=2)")
    ap.add_argument("--seq-len", type=int, default=4096)
    a = ap.parse_args()

    per_token = 2 * LAYERS * KV_HEADS * HEAD_DIM * a.kv_bytes
    budget = a.gpu_gb * 1e9 * a.mem_util - PARAMS * 2 - OVERHEAD
    per_seq = per_token * a.seq_len
    print(f"KV bytes/token = 2*{LAYERS}*{KV_HEADS}*{HEAD_DIM}*{a.kv_bytes:g} = {per_token:,.0f}")
    print(f"KV budget = {a.gpu_gb:g}e9*{a.mem_util} - {PARAMS * 2 / 1e9}e9 - {OVERHEAD / 1e9}e9 = {budget / 1e9:.2f} GB")
    print(f"per {a.seq_len}-token sequence = {per_seq / 1e9:.4f} GB; fits {budget / per_seq:.2f} sequences")

    rows = list(csv.DictReader(open(Path(__file__).parent / "bench_log.csv", encoding="utf-8")))
    print(f"\n{'bs':>3}{'prompt':>7}{'reported':>9}{'recount':>9}{'goodput':>9}{'decode':>8}"
          f"{'kv_pred':>8}{'kv_log':>7}{'preempt':>8}{'resid_s':>8}{'e2e>wall':>9}")
    for r in rows:
        b, p, g, n = (int(r[k]) for k in ("batch_size", "prompt_len", "gen_len", "num_requests"))
        wall, itl, ttft = float(r["wall_clock_s"]), float(r["itl_ms_p50"]) / 1e3, float(r["ttft_ms_p50"]) / 1e3
        recount = n * (p + g) / wall          # what the harness counts: prompt + generated
        goodput = n * g / wall                # generated tokens only
        decode = b / itl                      # independent of wall_clock and reported_tok_s
        kv_pred = min(1.0, b * (p + g) * per_token / budget)
        resid = wall - ttft - (g - 1) * itl   # wall time the p50 latencies do not explain
        late = "yes" if float(r["e2e_ms_p95"]) / 1e3 > wall else "no"
        print(f"{b:>3}{p:>7}{float(r['reported_tok_s']):>9.1f}{recount:>9.1f}{goodput:>9.1f}{decode:>8.1f}"
              f"{kv_pred:>8.2f}{float(r['kv_cache_util']):>7.2f}{r['preempted_seqs']:>8}{resid:>8.1f}{late:>9}")


if __name__ == "__main__":
    main()
