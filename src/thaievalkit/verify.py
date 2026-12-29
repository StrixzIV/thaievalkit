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


def progress(rows: list[dict], state: dict[str, dict]) -> dict:
    n = len(rows)
    y = sum(1 for r in rows if state.get(r["key"], {}).get("verify") == "y")
    no = sum(1 for r in rows if state.get(r["key"], {}).get("verify") == "n")
    corrected = sum(1 for r in rows if state.get(r["key"], {}).get("corrected_answer"))
    return {"total": n, "yes": y, "no": no, "verified": y + no,
            "remaining": n - y - no, "corrected": corrected}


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
            row = dict(rows[i], i=i, state=state.get(rows[i]["key"], {}))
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
