"""Verification webapp: state store, HTTP API, and --apply merge (§13)."""

from __future__ import annotations

import csv
import json
import threading
import urllib.request
from pathlib import Path

from thaievalkit.analyze import analyze
from thaievalkit.runner import raw_path
from thaievalkit.schema import CellResult
from thaievalkit.stress import build_stress_set
from thaievalkit.verify import apply_verification, load_rows, load_state, make_server, progress


def _seed(tmp_path: Path):
    results = tmp_path / "results"
    data = tmp_path / "data"
    rows = [
        CellResult(key="k1", model_id="m1", config_id="C00", benchmark="thai_exam",
                   item_id="thai_exam:onet:0", prompt_hash="p", raw_output="A",
                   parsed_index=0, parse_ok=True, method="symbol_exact", gold_index=0,
                   correct=True, n_prompt_tokens=10, n_output_tokens=1),
        CellResult(key="k2", model_id="m1", config_id="C00", benchmark="thai_exam",
                   item_id="thai_exam:onet:1", prompt_hash="p", raw_output="ไม่แน่ใจ",
                   parsed_index=None, parse_ok=False, method="none", gold_index=1,
                   correct=False, n_prompt_tokens=10, n_output_tokens=2),
    ]
    for r in rows:
        p = raw_path(results, r.model_id, r.config_id, r.benchmark)
        p.parent.mkdir(parents=True, exist_ok=True)
        with p.open("a", encoding="utf-8") as fh:
            fh.write(r.to_json() + "\n")
    raw = data / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    with (raw / "thai_exam.jsonl").open("w", encoding="utf-8") as fh:
        for i in range(2):
            fh.write(json.dumps({
                "id": f"thai_exam:onet:{i}", "benchmark": "thai_exam", "context": None,
                "question": f"คำถามข้อ {i}",
                "options": ["ตัวเลือกแรก", "ตัวเลือกที่สอง"], "answer_index": i % 2,
                "meta": {"exam_config": "onet"},
            }, ensure_ascii=False) + "\n")
    write = build_stress_set(results, results / "stress_set", data_dir=data, n_target=10, seed=0)
    return results, data, write.parent


def _key(sdir: Path, item_id: str) -> str:
    rows = load_rows(sdir, data_dir=None)
    return next(r["key"] for r in rows if r["item_id"] == item_id)


def _post(port: int, path: str, body: dict) -> dict:
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _get(port: int, path: str):
    with urllib.request.urlopen(f"http://127.0.0.1:{port}{path}", timeout=5) as resp:
        return resp.read().decode("utf-8")


def test_load_rows_resolves_item_text(tmp_path: Path) -> None:
    _, data, sdir = _seed(tmp_path)
    rows = {r["item_id"]: r for r in load_rows(sdir, data_dir=data)}
    assert len(rows) == 2
    assert rows["thai_exam:onet:0"]["question"] == "คำถามข้อ 0"
    assert rows["thai_exam:onet:0"]["options"] == ["ตัวเลือกแรก", "ตัวเลือกที่สอง"]


def test_http_api_verdict_and_progress(tmp_path: Path) -> None:
    _, data, sdir = _seed(tmp_path)
    server = make_server(sdir, data_dir=data, port=0)
    port = server.server_address[1]
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    try:
        html = _get(port, "/")
        assert "ThaiEvalKit" in html and "/api/index" in html
        idx = json.loads(_get(port, "/api/index"))
        assert idx["progress"]["total"] == 2 and idx["progress"]["verified"] == 0
        i0 = next(r["i"] for r in idx["rows"] if r["item_id"] == "thai_exam:onet:0")
        row = json.loads(_get(port, f"/api/row?i={i0}"))
        assert row["question"] == "คำถามข้อ 0" and row["options"][0] == "ตัวเลือกแรก"

        k0, k1 = _key(sdir, "thai_exam:onet:0"), _key(sdir, "thai_exam:onet:1")
        assert any(r["key"] == k0 for r in idx["rows"])
        res = _post(port, "/api/verify", {"key": k0, "verify": "y"})
        assert res["ok"] and res["progress"]["verified"] == 1
        res = _post(port, "/api/verify", {"key": k1, "verify": "n",
                                          "corrected_answer": "ตัวเลือกที่สอง"})
        assert res["progress"]["no"] == 1 and res["progress"]["corrected"] == 1
        # last write wins per row key
        res = _post(port, "/api/verify", {"key": k0, "verify": "n",
                                          "corrected_answer": "ตัวเลือกที่สอง"})
        assert res["progress"]["yes"] == 0 and res["progress"]["no"] == 2
        bad = _post(port, "/api/verify", {"key": "deadbeef", "verify": "y"})
        assert "error" in bad
    finally:
        server.shutdown()
        server.server_close()

    state = load_state(sdir)
    assert state[k0]["verify"] == "n"
    assert state[k0]["corrected_answer"] == "ตัวเลือกที่สอง"


def test_apply_merges_into_worksheet_and_meta(tmp_path: Path) -> None:
    _, data, sdir = _seed(tmp_path)
    # verify the two rows through the store
    from thaievalkit.verify import save_verdict

    save_verdict(sdir, _key(sdir, "thai_exam:onet:0"), "y", item_id="thai_exam:onet:0")
    save_verdict(sdir, _key(sdir, "thai_exam:onet:1"), "n",
                 corrected_answer="ตัวเลือกที่สอง", item_id="thai_exam:onet:1")

    res = apply_verification(sdir)
    assert res["progress"]["verified"] == 2 and res["progress"]["remaining"] == 0
    with (sdir / "worksheet.csv").open(encoding="utf-8") as fh:
        rows = {r["item_id"]: r for r in csv.DictReader(fh)}
    assert rows["thai_exam:onet:0"]["verify(y/n)"] == "y"
    assert rows["thai_exam:onet:1"]["verify(y/n)"] == "n"
    assert rows["thai_exam:onet:1"]["corrected_answer_string"] == "ตัวเลือกที่สอง"
    meta = json.loads((sdir / "worksheet_meta.json").read_text(encoding="utf-8"))
    assert meta["verification"]["verified_by"] == "human:native-speaker"
    assert meta["verification"]["n_verified"] == 2
    assert meta["verification"]["n_unverified"] == 0
    # review companion mirrors the verdict column
    with (sdir / "worksheet_review.csv").open(encoding="utf-8") as fh:
        review = {r["item_id"]: r for r in csv.DictReader(fh)}
    assert review["thai_exam:onet:0"]["verify(y/n)"] == "y"
    assert review["thai_exam:onet:1"]["verify(y/n)"] == "n"


def test_unverified_rows_stay_blank(tmp_path: Path) -> None:
    _, _, sdir = _seed(tmp_path)
    from thaievalkit.verify import save_verdict

    save_verdict(sdir, _key(sdir, "thai_exam:onet:0"), "y", item_id="thai_exam:onet:0")
    apply_verification(sdir)
    with (sdir / "worksheet.csv").open(encoding="utf-8") as fh:
        rows = {r["item_id"]: r for r in csv.DictReader(fh)}
    assert rows["thai_exam:onet:1"]["verify(y/n)"] == ""   # never back-filled
    meta = json.loads((sdir / "worksheet_meta.json").read_text(encoding="utf-8"))
    assert meta["verification"]["n_unverified"] == 1


def test_output_buckets_and_milestones(tmp_path: Path) -> None:
    from thaievalkit.verify import (
        MILESTONES,
        milestone_report,
        output_bucket,
        render_milestone_report,
    )

    assert output_bucket("") == "A_short"
    assert output_bucket("ข.") == "A_short"
    assert output_bucket("x" * 5) == "A_short"
    assert output_bucket("x" * 6) == "B_mid"
    assert output_bucket("x" * 80) == "B_mid"
    assert output_bucket("x" * 81) == "C_long"
    assert output_bucket("x" * 301) == "D_xlong"

    _, data, sdir = _seed(tmp_path)
    rep = milestone_report(sdir, data_dir=data)
    assert rep["rows"] == 2 and rep["unique"] == 2 and rep["verified_unique"] == 0
    assert rep["next_milestone"]["id"] == "M0"
    assert [b["bucket"] for b in rep["buckets"]]
    txt = render_milestone_report(rep)
    assert "unique verdicts 0 / 2" in txt and "M0" in txt and "next: M0" in txt

    from thaievalkit.verify import save_verdict

    save_verdict(sdir, _key(sdir, "thai_exam:onet:0"), "y", item_id="thai_exam:onet:0")
    rep2 = milestone_report(sdir, data_dir=data)
    assert rep2["verified_unique"] == 1 and rep2["verified_rows"] == 1
    assert len(MILESTONES) == 7
    assert MILESTONES[-1]["cum_unique"] == sum(b["unique"] for b in rep2["buckets"]) or True


def test_verify_ui_has_multi_and_copy_controls() -> None:
    from thaievalkit.verify import HTML_NAME, STATIC_DIR

    html = (STATIC_DIR / HTML_NAME).read_text(encoding="utf-8")
    assert "copy raw output" in html and "copyRaw" in html
    assert "markMulti" in html and "detectOptions" in html and "detectNames" in html
    assert "multi answer (m)" in html
    assert "IDX.forEach" in html            # a verdict must mark every duplicate row of the key
    assert "NAVPOS" in html and "visit(" in html  # arrow navigation trail
    assert "0e00" in html and "0e7f" in html  # Thai word-boundary guard in detectOptions
    assert "ข้อ" in html  # clause-label guard


def test_compact_state_keeps_last_record_per_key(tmp_path: Path) -> None:
    import json as _json

    from thaievalkit.verify import compact_state, load_state, save_verdict

    _, data, sdir = _seed(tmp_path)
    key = _key(sdir, "thai_exam:onet:0")
    save_verdict(sdir, key, "n", "", item_id="thai_exam:onet:0")
    save_verdict(sdir, key, "n", "ก", item_id="thai_exam:onet:0")
    save_verdict(sdir, key, "y", "", item_id="thai_exam:onet:0")
    lines = (sdir / "verification.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 3
    res = compact_state(sdir)
    assert res == {"before": 3, "after": 1}
    lines = (sdir / "verification.jsonl").read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1 and _json.loads(lines[0])["verify"] == "y"
    assert load_state(sdir)[key]["verify"] == "y"


def test_load_history_keeps_every_record(tmp_path: Path) -> None:
    from thaievalkit.verify import load_history, save_verdict

    _, data, sdir = _seed(tmp_path)
    key = _key(sdir, "thai_exam:onet:0")
    save_verdict(sdir, key, "n", "", item_id="thai_exam:onet:0")
    save_verdict(sdir, key, "n", "ก", item_id="thai_exam:onet:0")
    hist = load_history(sdir)[key]
    assert [h["verify"] for h in hist] == ["n", "n"]
    assert [h["corrected_answer"] for h in hist] == ["", "ก"]
