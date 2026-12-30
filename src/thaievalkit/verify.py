"""Local verification webapp for the §13 extraction stress-set worksheet.

    python -m thaievalkit verify --dir results/stress_set            # serve on 127.0.0.1:8765
    python -m thaievalkit verify --dir results/stress_set --apply    # merge back into worksheet.csv

State is kept in `verification.jsonl` (append-only, last write per item_id wins) so the
pass is resumable and never edits the CSV in place. `--apply` writes the `verify(y/n)`
column (plus `corrected_answer_string`) into `worksheet.csv` and updates
`worksheet_meta.json` with `verified_by` and the counts.
"""

from __future__ import annotations

import csv
import json
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .stress import load_item_index, row_key

VERIFY_FILE = "verification.jsonl"
STATIC_DIR = Path(__file__).parent / "static"
HTML_NAME = "verify.html"

APPLIED_COLUMNS = ["item_id", "benchmark", "raw_output", "gold_option_text",
                   "proposed_answer_string", "corrected_answer_string", "verify(y/n)"]

_LOCK = threading.Lock()


def _now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


# --- loading ------------------------------------------------------------------------------


def _parse_options_cell(cell: str) -> list[str]:
    """Parse the `[1] a | [2] b` option cell written by stress.py."""
    out = []
    for part in (cell or "").split(" | "):
        part = part.strip()
        if not part:
            continue
        if part.startswith("[") and "] " in part:
            part = part.split("] ", 1)[1]
        out.append(part)
    return out


def load_rows(stress_dir: str | Path, data_dir: str | Path | None = "data") -> list[dict]:
    """Rows for the verifier: review CSV (item text) with data/raw as authoritative join."""
    d = Path(stress_dir)
    review = d / "worksheet_review.csv"
    worksheet = d / "worksheet.csv"
    items = load_item_index(data_dir) if data_dir and Path(data_dir).exists() else {}

    rows: list[dict] = []
    src = review if review.exists() else worksheet
    if not src.exists():
        raise FileNotFoundError(f"no worksheet in {d} (run `python -m thaievalkit stress` first)")
    with src.open(encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            item = items.get(r["item_id"])
            if item:
                options = list(item.get("options") or [])
                question = item.get("question") or ""
                context = item.get("context") or ""
            else:
                options = _parse_options_cell(r.get("options", ""))
                question = r.get("question", "")
                context = r.get("context", "")
            raw_output = r.get("raw_output", "")
            rows.append({
                "key": r.get("row_key") or row_key(r["item_id"], raw_output),
                "item_id": r["item_id"],
                "benchmark": r["benchmark"],
                "model_id": r.get("model_id", ""),
                "config_id": r.get("config_id", ""),
                "context": context,
                "question": question,
                "options": options,
                "raw_output": raw_output,
                "proposed_answer_string": r.get("proposed_answer_string", ""),
                "proposed_option_text": r.get("proposed_option_text", ""),
                "gold_option_text": r.get("gold_option_text", ""),
            })
    return rows


# --- state --------------------------------------------------------------------------------


def load_state(stress_dir: str | Path) -> dict[str, dict]:
    p = Path(stress_dir) / VERIFY_FILE
    state: dict[str, dict] = {}
    if p.exists():
        with p.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                k = rec.get("key") or row_key(rec.get("item_id", ""), rec.get("raw_output", ""))
                state[k] = rec
    return state


def load_history(stress_dir: str | Path) -> dict[str, list[dict]]:
    """Every record per row_key, in the order written (for the decision-history panel)."""
    p = Path(stress_dir) / VERIFY_FILE
    hist: dict[str, list[dict]] = {}
    if p.exists():
        with p.open(encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                k = rec.get("key") or row_key(rec.get("item_id", ""), rec.get("raw_output", ""))
                hist.setdefault(k, []).append(rec)
    return hist


def save_verdict(stress_dir: str | Path, key: str, verify: str,
                 corrected_answer: str = "", note: str = "", item_id: str = "") -> dict:
    """Append one verdict record to verification.jsonl (last write per row key wins)."""
    if verify not in ("y", "n", ""):
        raise ValueError(f"verify must be 'y', 'n' or '', got {verify!r}")
    d = Path(stress_dir)
    d.mkdir(parents=True, exist_ok=True)
    rec = {
        "key": key,
        "item_id": item_id,
        "verify": verify,
        "corrected_answer": corrected_answer,
        "note": note,
        "ts": _now(),
    }
    with _LOCK:
        with (d / VERIFY_FILE).open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def compact_state(stress_dir: str | Path) -> dict:
    """Collapse verification.jsonl to one record per row_key (the last write wins).

    The log is append-only during a pass (every keypress appends), so it naturally
    contains several records per key; this is a cleanup only — the verdicts are the same.
    """
    p = Path(stress_dir) / VERIFY_FILE
    if not p.exists():
        return {"before": 0, "after": 0}
    recs = []
    with p.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                try:
                    recs.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    last: dict[str, dict] = {}
    for rec in reversed(recs):
        k = rec.get("key") or row_key(rec.get("item_id", ""), rec.get("raw_output", ""))
        if k not in last:
            last[k] = rec
    ordered = list(reversed(list(last.values())))
    with p.open("w", encoding="utf-8") as fh:
        for rec in ordered:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return {"before": len(recs), "after": len(ordered)}


def progress(rows: list[dict], state: dict[str, dict]) -> dict:
    n = len(rows)
    y = sum(1 for r in rows if state.get(r["key"], {}).get("verify") == "y")
    no = sum(1 for r in rows if state.get(r["key"], {}).get("verify") == "n")
    corrected = sum(1 for r in rows if state.get(r["key"], {}).get("corrected_answer"))
    uniq = {r["key"] for r in rows}
    uniq_done = sum(1 for k in uniq
                    if state.get(k, {}).get("verify") in ("y", "n"))
    return {"total": n, "yes": y, "no": no, "verified": y + no,
            "remaining": n - y - no, "corrected": corrected,
            "unique_total": len(uniq), "unique_verified": uniq_done,
            "unique_remaining": len(uniq) - uniq_done}


# --- milestones ---------------------------------------------------------------------------

def output_bucket(raw: str) -> str:
    """Effort bucket by output length (the same split the milestone plan uses)."""
    n = len(raw)
    if n <= 5:
        return "A_short"
    if n <= 80:
        return "B_mid"
    if n <= 300:
        return "C_long"
    return "D_xlong"


# Stage plan: cumulative targets in UNIQUE verdicts (identical item+raw_output collapse).
MILESTONES = [
    {"id": "M0", "name": "calibration", "cum_unique": 60, "min": None, "max": 60,
     "gate": "rubric locked; 2 reviewers, 30 double-coded, agreement >= 90 % (kappa >= 0.80)"},
    {"id": "M1", "name": "contract sample", "cum_unique": 300, "min": None, "max": 300,
     "gate": "all 16 configs >= 5 verdicts, all 5 benchmarks >= 40; extractor error table + "
             "strict-parser loss bound; 10 % double-coded"},
    {"id": "M2", "name": "short outputs (<=5 chars)", "cum_unique": 2597,
     "min": None, "max": 5, "complete_bucket": "A_short", "gate": "bucket A 100 %, spot-check 10 %"},
    {"id": "M3", "name": "mid outputs (6-80 chars)", "cum_unique": 3975,
     "min": 6, "max": 80, "complete_bucket": "B_mid", "gate": "bucket B 100 %, spot-check 10 %"},
    {"id": "M4", "name": "long outputs (81-300 chars)", "cum_unique": 5358,
     "min": 81, "max": 300, "complete_bucket": "C_long", "gate": "bucket C 100 %, spot-check 10 %"},
    {"id": "M5", "name": "very long / thinking (>300 chars)", "cum_unique": 5635,
     "min": 301, "max": None, "complete_bucket": "D_xlong", "gate": "bucket D 100 %, spot-check 10 %"},
    {"id": "M6", "name": "close-out", "cum_unique": 5635, "min": None, "max": None,
     "gate": "verify --apply, agreement report, dataset card counts, HF upload"},
]


def milestone_report(stress_dir: str | Path, data_dir: str | Path | None = "data") -> dict:
    rows = load_rows(stress_dir, data_dir=data_dir)
    state = load_state(stress_dir)
    by_key: dict[str, dict] = {}
    for r in rows:
        by_key.setdefault(r["key"], r)
    done_keys = {k for k in by_key if state.get(k, {}).get("verify") in ("y", "n")}

    buckets: dict[str, dict] = {}
    for k, r in by_key.items():
        b = output_bucket(r["raw_output"])
        d = buckets.setdefault(b, {"bucket": b, "unique": 0, "verified": 0,
                                   "rows": 0, "rows_verified": 0})
        d["unique"] += 1
        if k in done_keys:
            d["verified"] += 1
    # rows per bucket (counts every row, including duplicates of a verified key)
    for r in rows:
        b = output_bucket(r["raw_output"])
        buckets[b]["rows"] += 1
        if r["key"] in done_keys:
            buckets[b]["rows_verified"] += 1

    prog = progress(rows, state)
    stages = []
    for m in MILESTONES:
        s = dict(m)
        s["reached"] = prog["unique_verified"] >= m["cum_unique"]
        if m.get("complete_bucket"):
            b = buckets.get(m["complete_bucket"], {})
            s["bucket"] = b.get("bucket")
            s["bucket_unique"] = b.get("unique", 0)
            s["bucket_verified"] = b.get("verified", 0)
        stages.append(s)

    benchmarks: dict[str, dict] = {}
    configs: dict[str, dict] = {}
    for r in rows:
        b = benchmarks.setdefault(r["benchmark"], {"rows": 0, "verified": 0})
        c = configs.setdefault(r.get("config_id") or "?", {"rows": 0, "verified": 0})
        b["rows"] += 1
        c["rows"] += 1
        if r["key"] in done_keys:
            b["verified"] += 1
            c["verified"] += 1

    return {
        "rows": prog["total"], "unique": prog["unique_total"],
        "verified_rows": prog["verified"], "verified_unique": prog["unique_verified"],
        "unique_remaining": prog["unique_remaining"],
        "percent_unique": round(100 * prog["unique_verified"] / max(prog["unique_total"], 1), 1),
        "buckets": [buckets[b] for b in sorted(buckets)],
        "stages": stages,
        "benchmarks": benchmarks, "configs": configs,
        "next_milestone": next((s for s in stages if not s["reached"]), None),
    }


def render_milestone_report(rep: dict) -> str:
    lines = []
    lines.append(f"rows {rep['verified_rows']} / {rep['rows']} verified  ·  "
                 f"unique verdicts {rep['verified_unique']} / {rep['unique']} "
                 f"({rep['percent_unique']} %)")
    lines.append("")
    lines.append(f"{'bucket':8s} {'unique':>7s} {'done':>7s} {'rows':>7s} {'rows done':>10s}")
    for b in rep["buckets"]:
        lines.append(f"{b['bucket']:8s} {b['unique']:7d} {b['verified']:7d} "
                     f"{b['rows']:7d} {b['rows_verified']:10d}")
    lines.append("")
    lines.append(f"{'stage':4s} {'target':>7s} {'reached':>8s}  {'name':32s} gate")
    for s in rep["stages"]:
        lines.append(f"{s['id']:4s} {s['cum_unique']:7d} {'yes' if s['reached'] else 'no':>8s}  "
                     f"{s['name']:32s} {s['gate']}")
    nxt = rep.get("next_milestone")
    lines.append("")
    lines.append("next: " + (f"{nxt['id']} {nxt['name']} — target {nxt['cum_unique']} unique verdicts"
                             f" (need {max(nxt['cum_unique'] - rep['verified_unique'], 0)} more)"
                             if nxt else "all milestones reached — run verify --apply"))
    lines.append("")
    lines.append("by benchmark (rows): " + "  ".join(
        f"{k} {v['verified']}/{v['rows']}" for k, v in sorted(rep["benchmarks"].items())))
    lines.append("by config (rows):    " + "  ".join(
        f"{k} {v['verified']}/{v['rows']}" for k, v in sorted(rep["configs"].items())))
    return "\n".join(lines)


# --- apply --------------------------------------------------------------------------------


def apply_verification(stress_dir: str | Path) -> dict:
    """Merge verification.jsonl into worksheet.csv + worksheet_meta.json."""
    d = Path(stress_dir)
    rows = load_rows(d, data_dir=None) if (d / "worksheet_review.csv").exists() else None
    worksheet = d / "worksheet.csv"
    with worksheet.open(encoding="utf-8") as fh:
        ws_rows = list(csv.DictReader(fh))
    if rows is None:
        rows = ws_rows
    state = load_state(d)

    out_rows = []
    for r in ws_rows:
        verdict = state.get(row_key(r["item_id"], r.get("raw_output", "")), {})
        out_rows.append({
            "item_id": r["item_id"],
            "benchmark": r["benchmark"],
            "raw_output": r["raw_output"],
            "gold_option_text": r.get("gold_option_text", ""),
            "proposed_answer_string": r.get("proposed_answer_string", ""),
            "corrected_answer_string": verdict.get("corrected_answer", ""),
            "verify(y/n)": verdict.get("verify", ""),
        })
    with worksheet.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=APPLIED_COLUMNS)
        w.writeheader()
        for row in out_rows:
            w.writerow(row)

    # mirror the verdict column into the review companion when present
    review = d / "worksheet_review.csv"
    if review.exists():
        with review.open(encoding="utf-8") as fh:
            rev_rows = list(csv.DictReader(fh))
            rev_fields = list(rev_rows[0].keys()) if rev_rows else []
        if "verify(y/n)" in rev_fields:
            for r in rev_rows:
                r["verify(y/n)"] = state.get(r.get("row_key") or row_key(r["item_id"], r.get("raw_output", "")), {}).get("verify", "")
            with review.open("w", encoding="utf-8", newline="") as fh:
                w = csv.DictWriter(fh, fieldnames=rev_fields)
                w.writeheader()
                for r in rev_rows:
                    w.writerow(r)

    prog = progress(rows, state)
    meta_path = d / "worksheet_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    meta.setdefault("verification", {})
    meta["verification"].update({
        "protocol": "native speaker fills verify(y/n); blank rows are unverified",
        "verified_by": "human:native-speaker" if prog["verified"] else None,
        "n_verified": prog["verified"],
        "n_yes": prog["yes"],
        "n_no": prog["no"],
        "n_unverified": prog["remaining"],
        "n_corrected": prog["corrected"],
        "applied_at": _now(),
    })
    meta["columns"] = APPLIED_COLUMNS
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"progress": prog, "worksheet": str(worksheet)}


# --- server -------------------------------------------------------------------------------


class _Handler(BaseHTTPRequestHandler):
    stress_dir: Path = Path("results/stress_set")
    data_dir: Path | None = Path("data")

    def log_message(self, format, *args):  # noqa: A002  (quieter console)
        pass

    def _json(self, obj, code: int = 200) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _html(self, text: str) -> None:
        body = text.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        url = urlparse(self.path)
        if url.path in ("/", "/index.html"):
            html = (STATIC_DIR / HTML_NAME).read_text(encoding="utf-8")
            return self._html(html)
        if url.path == "/api/index":
            rows = load_rows(self.stress_dir, data_dir=self.data_dir)
            state = load_state(self.stress_dir)
            index = [{"i": i, "key": r["key"], "item_id": r["item_id"],
                      "benchmark": r["benchmark"], "model_id": r.get("model_id", ""),
                      "config_id": r.get("config_id", ""),
                      "verify": state.get(r["key"], {}).get("verify", ""),
                      "corrected_answer": state.get(r["key"], {}).get("corrected_answer", "")}
                     for i, r in enumerate(rows)]
            return self._json({"rows": index, "progress": progress(rows, state)})
        if url.path == "/api/row":
            qs = parse_qs(url.query)
            try:
                i = int(qs.get("i", ["-1"])[0])
            except ValueError:
                i = -1
            rows = load_rows(self.stress_dir, data_dir=self.data_dir)
            if not (0 <= i < len(rows)):
                return self._json({"error": "no such row"}, 404)
            state = load_state(self.stress_dir)
            hist = load_history(self.stress_dir)
            row = dict(rows[i], i=i, state=state.get(rows[i]["key"], {}),
                       history=hist.get(rows[i]["key"], [])[-25:])
            return self._json(row)
        if url.path == "/api/status":
            rows = load_rows(self.stress_dir, data_dir=self.data_dir)
            return self._json(progress(rows, load_state(self.stress_dir)))
        return self._json({"error": "not found"}, 404)

    def do_POST(self):  # noqa: N802
        url = urlparse(self.path)
        if url.path != "/api/verify":
            return self._json({"error": "not found"}, 404)
        length = int(self.headers.get("Content-Length") or 0)
        try:
            body = json.loads(self.rfile.read(length) or b"{}")
        except json.JSONDecodeError:
            return self._json({"error": "bad json"}, 400)
        return self._json(_apply_post(self.stress_dir, self.data_dir, body))


def _apply_post(stress_dir: Path, data_dir: Path | None, body: dict) -> dict:
    rows = load_rows(stress_dir, data_dir=data_dir)
    keys = {r["key"]: r for r in rows}
    key = body.get("key")
    if key not in keys:
        # backward compat: resolve a row by item_id when the row is unique
        matches = [r for r in rows if r["item_id"] == body.get("item_id")]
        if len(matches) != 1:
            return {"error": "unknown row key"}
        key = matches[0]["key"]
    save_verdict(stress_dir, key, str(body.get("verify") or ""),
                 body.get("corrected_answer", "") or "", body.get("note", "") or "",
                 item_id=keys[key]["item_id"])
    state = load_state(stress_dir)
    return {"ok": True, "progress": progress(rows, state)}


def make_server(stress_dir: str | Path, data_dir: str | Path | None = "data",
                host: str = "127.0.0.1", port: int = 8765) -> ThreadingHTTPServer:
    class Handler(_Handler):
        pass

    Handler.stress_dir = Path(stress_dir)
    Handler.data_dir = Path(data_dir) if data_dir else None
    return ThreadingHTTPServer((host, port), Handler)


def serve(stress_dir: str | Path, data_dir: str | Path | None = "data",
          host: str = "127.0.0.1", port: int = 8765, open_browser: bool = True,
          log=print) -> None:
    """Serve the verifier until Ctrl-C."""
    server = make_server(stress_dir, data_dir, host, port)
    url = f"http://{host}:{server.server_address[1]}/"
    log(f"[verify] serving {stress_dir} at {url}  (Ctrl-C to stop)")
    if open_browser:
        try:
            import webbrowser

            webbrowser.open(url)
        except Exception:
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        log("\n[verify] stopped")
    finally:
        server.server_close()
