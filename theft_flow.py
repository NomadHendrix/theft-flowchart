#!/usr/bin/env python3
"""Thought-experiment flowchart runner for Penal Code art. 235 (theft). Stdlib only."""
import argparse
import http.client
import json
import math
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FLOWCHART = os.path.join(HERE, "flowchart.json")
README = os.path.join(HERE, "README.md")
JEV_CMD = ["jev", "ask"]
JEV_TIMEOUT = 120

QKEYS = ("id", "kind", "label", "question", "criteria", "yes", "no", "if_contested",
         "statutes", "sources", "note")
TKEYS = ("id", "kind", "category", "label", "text", "statutes", "sources")
CATS = ("path_end", "exit", "not_established", "special")
STATUS_JA = {"primary": "原典確認", "secondary": "二次資料のみ", "statute": "法令"}
JA = {"yes": "はい", "no": "いいえ", "contested": "争いあり"}
LIVE_NOTICE = "注意: 事実テキストは Jev の外部APIへ送信されます。架空の事実だけを使ってください。"
ERR_CODE = re.compile(r"^[a-z0-9_]{1,40}$")


def load(path=FLOWCHART):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def validate(fc):
    errs = []
    nodes = fc.get("nodes", [])
    ids = [n.get("id") for n in nodes]
    for i in set(x for x in ids if ids.count(x) > 1):
        errs.append("duplicate id: %s" % i)
    byid = {}
    for n in nodes:
        byid.setdefault(n.get("id"), n)
    sources = fc.get("sources", {})
    start = fc.get("start")
    if start not in byid:
        errs.append("start missing")
    elif byid[start].get("kind") != "question":
        errs.append("start is not a question")
    for n in nodes:
        nid, kind = n.get("id"), n.get("kind")
        if kind == "question":
            for k in QKEYS:
                if k not in n:
                    errs.append("%s: missing key %s" % (nid, k))
            if n.get("if_contested") not in ("yes", "no"):
                errs.append("%s: bad if_contested" % nid)
            for side in ("yes", "no"):
                if n.get(side) not in byid:
                    errs.append("%s: dangling %s" % (nid, side))
            if not set(n.get("flags", {})) <= {"yes", "no"}:
                errs.append("%s: bad flags keys" % nid)
        elif kind == "terminal":
            for k in TKEYS:
                if k not in n:
                    errs.append("%s: missing key %s" % (nid, k))
            if n.get("category") not in CATS:
                errs.append("%s: bad category" % nid)
        else:
            errs.append("%s: unknown kind" % nid)
        for sid in n.get("sources", []):
            if sid not in sources:
                errs.append("%s: unknown source %s" % (nid, sid))
    for sid, s in sources.items():
        url = s.get("url")
        if not isinstance(url, str) or not url.startswith("https://"):
            errs.append("%s: url must start with https://" % sid)
        if s.get("status") not in ("primary", "secondary", "statute"):
            errs.append("%s: bad status" % sid)
    if fc.get("state_template", "").count("{facts}") != 1:
        errs.append("state_template must contain {facts} exactly once")
    try:
        th = fc["thresholds"]
        ok = 0 < th["no_max"] < th["yes_min"] < 1
    except (KeyError, TypeError):
        ok = False
    if not ok:
        errs.append("thresholds must satisfy 0 < no_max < yes_min < 1")
    state, cyc = {}, [False]

    def visit(nid):
        if state.get(nid) == 1:
            cyc[0] = True
            return
        if state.get(nid) == 2:
            return
        state[nid] = 1
        n = byid.get(nid, {})
        if n.get("kind") == "question":
            for t in (n.get("yes"), n.get("no")):
                if t in byid:
                    visit(t)
        state[nid] = 2

    if start in byid:
        visit(start)
    if cyc[0]:
        errs.append("cycle detected")
    for nid in byid:
        if nid not in state:
            errs.append("unreachable from start: %s" % nid)
    return errs


def decide(p, thresholds):
    if p >= thresholds["yes_min"]:
        return "yes"
    if p <= thresholds["no_max"]:
        return "no"
    return "contested"


def run(fc, facts, ask):
    by = {n["id"]: n for n in fc["nodes"]}
    state = fc["state_template"].format(facts=facts)
    nid = fc["start"]
    path, contested, flags, citations = [], [], [], {}
    while True:
        node = by[nid]
        citations[nid] = node["sources"]
        if node["kind"] == "terminal":
            break
        p = ask(state, node)
        d = decide(p, fc["thresholds"])
        taken = node["if_contested"] if d == "contested" else d
        other = "no" if taken == "yes" else "yes"
        if d == "contested":
            contested.append({"node": nid, "p": p, "assumed": taken, "alternative": node[other],
                              "alternative_flag": node.get("flags", {}).get(other)})
        if node.get("flags", {}).get(taken):
            flags.append(node["flags"][taken])
        path.append({"node": nid, "p": p, "decision": d, "taken": taken})
        nid = node[taken]
    return {"path": path, "terminal": node["id"], "terminal_label": node["label"],
            "terminal_text": node["text"], "conditional": bool(contested),
            "contested": contested, "flags": flags, "citations": citations}


def stub_ask(answers):
    def ask(state, node):
        return float(answers[node["id"]])
    return ask


def nemotron_ask(state, node, host="127.0.0.1", port=None):
    if port is None:
        port = os.getenv("THEFT_NEMOTRON_PORT") or os.getenv("HERMES_NEMOTRON_PORT") or 18947
    try:
        nid = node["id"]
        question = {"type": "noul", "instructions": node["question"], "criteria": node["criteria"]}
        body = {"model": "decision", "state": {"evidence": state}, "questions": {nid: question}}
        conn = http.client.HTTPConnection(host, int(port), timeout=120)
        try:
            conn.request("POST", "/v1/systemone", body=json.dumps(body),
                         headers={"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError(f"nemotron: HTTP {response.status}")
            data = json.loads(response.read())
        finally:
            conn.close()
        if data["model"] != "decision":
            raise RuntimeError("nemotron: unexpected model")
        p = data["answers"][nid]["noul"]
        if type(p) not in (int, float) or not math.isfinite(p) or not 0 <= p <= 1:
            raise RuntimeError("nemotron: invalid probability")
        return float(p)
    except (OSError, http.client.HTTPException, ValueError, TypeError, KeyError, OverflowError) as e:
        raise RuntimeError(f"nemotron: {type(e).__name__}") from e


def nemotron_ask_batch(fc, state, host="127.0.0.1", port=None, chunk_size=6):
    if port is None:
        port = os.getenv("THEFT_NEMOTRON_PORT") or os.getenv("HERMES_NEMOTRON_PORT") or 18947
    questions = [(n["id"], {"type": "noul", "instructions": n["question"],
                            "criteria": n["criteria"]})
                 for n in fc["nodes"] if n.get("kind") == "question"]
    results = {}
    try:
        port = int(port)
        for i in range(0, len(questions), chunk_size):
            chunk = questions[i:i + chunk_size]
            body = {"model": "decision", "state": {"evidence": state},
                    "questions": dict(chunk)}
            conn = http.client.HTTPConnection(host, port, timeout=60)
            try:
                conn.request("POST", "/v1/systemone", body=json.dumps(body),
                             headers={"Content-Type": "application/json"})
                response = conn.getresponse()
                if response.status != 200:
                    raise RuntimeError(f"nemotron: HTTP {response.status}")
                data = json.loads(response.read())
            finally:
                conn.close()
            if data["model"] != "decision":
                raise RuntimeError("nemotron: unexpected model")
            answers = data["answers"]
            for nid, _ in chunk:
                p = answers[nid]["noul"]
                if type(p) not in (int, float) or not math.isfinite(p) or not 0 <= p <= 1:
                    raise RuntimeError("nemotron: invalid probability")
                results[nid] = float(p)
    except (OSError, http.client.HTTPException, ValueError, TypeError, KeyError, OverflowError) as e:
        raise RuntimeError(f"nemotron: {type(e).__name__}") from e
    return results


def make_nemotron_ask(fc, host="127.0.0.1", port=None, chunk_size=1):
    if chunk_size != 1:
        cache = {}

        def ask_batch(state, node):
            if state not in cache:
                cache[state] = nemotron_ask_batch(fc, state, host=host, port=port,
                                                  chunk_size=chunk_size)
            return cache[state][node["id"]]
        return ask_batch

    if port is None:
        port = os.getenv("THEFT_NEMOTRON_PORT") or os.getenv("HERMES_NEMOTRON_PORT") or 18947
    port = int(port)
    cache = {}
    conn = [None]

    def drop_connection():
        c = conn[0]
        conn[0] = None
        if c is not None:
            try:
                c.close()
            except OSError:
                pass

    def fetch(state, node):
        nid = node["id"]
        question = {"type": "noul", "instructions": node["question"],
                    "criteria": node["criteria"]}
        body = {"model": "decision", "state": {"evidence": state},
                "questions": {nid: question}}
        payload = json.dumps(body)
        for attempt in (0, 1):
            if conn[0] is None:
                conn[0] = http.client.HTTPConnection(host, port, timeout=120)
            c = conn[0]
            try:
                c.request("POST", "/v1/systemone", body=payload,
                          headers={"Content-Type": "application/json"})
                response = c.getresponse()
                if response.status != 200:
                    drop_connection()
                    raise RuntimeError(f"nemotron: HTTP {response.status}")
                raw = response.read()
                break
            except (http.client.RemoteDisconnected, http.client.BadStatusLine, OSError):
                drop_connection()
                if attempt == 1:
                    raise
        data = json.loads(raw)
        if data["model"] != "decision":
            raise RuntimeError("nemotron: unexpected model")
        p = data["answers"][nid]["noul"]
        if type(p) not in (int, float) or not math.isfinite(p) or not 0 <= p <= 1:
            raise RuntimeError("nemotron: invalid probability")
        return float(p)

    def ask(state, node):
        cached = cache.setdefault(state, {})
        nid = node["id"]
        if nid not in cached:
            try:
                cached[nid] = fetch(state, node)
            except (OSError, http.client.HTTPException, ValueError, TypeError,
                    KeyError, OverflowError) as e:
                raise RuntimeError(f"nemotron: {type(e).__name__}") from e
        return cached[nid]
    return ask


def jev_ask(state, node):
    req = {"state": state, "questions": [{"id": node["id"], "type": "noul",
                                          "instructions": node["question"],
                                          "criteria": node["criteria"]}]}
    try:
        proc = subprocess.run(JEV_CMD, input=json.dumps(req, ensure_ascii=False),
                              capture_output=True, encoding="utf-8", errors="replace",
                              timeout=JEV_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise RuntimeError("jev: timeout")
    except FileNotFoundError:
        raise RuntimeError("jev: not_found")
    except OSError:
        raise RuntimeError("jev: os_error")
    try:
        out = json.loads(proc.stdout or "{}")
    except ValueError:
        out = None
    if not isinstance(out, dict):
        if proc.returncode != 0:
            raise RuntimeError("jev: exit %d" % proc.returncode)
        raise RuntimeError("jev: bad_output")
    if proc.returncode != 0 or "error" in out:
        code = out.get("error")
        if not isinstance(code, str) or not ERR_CODE.match(code):
            code = "error" if "error" in out else "exit %d" % proc.returncode
        raise RuntimeError("jev: " + code)
    try:
        v = out["answers"][node["id"]]["noul"]
    except (KeyError, TypeError):
        raise RuntimeError("jev: bad_output")
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise RuntimeError("jev: bad_output")
    p = float(v)
    if not 0 <= p <= 1:
        raise RuntimeError("jev: out_of_range")
    return p


def mermaid(fc):
    lines = ["flowchart TD"]
    for n in fc["nodes"]:
        label = n["label"].replace('"', "#quot;")
        if n["kind"] == "question":
            lines.append("  " + n["id"] + '{"' + label + '"}')
            lines.append("  " + n["id"] + " -->|はい| " + n["yes"])
            lines.append("  " + n["id"] + " -->|いいえ| " + n["no"])
        else:
            lines.append("  " + n["id"] + '(["' + label + '"])')
    return "\n".join(lines)


def sources_table(fc):
    rows = ["| ID | 裁判所・日付・種別 | 事件番号 | 掲載 | 検証 | URL |", "|---|---|---|---|---|---|"]
    dash = "—"
    for sid, s in fc["sources"].items():
        head = " ".join(x for x in (s.get("court"), s.get("date"), s.get("type")) if x) or dash
        rows.append("| %s | %s | %s | %s | %s | %s |" % (
            sid, head, s.get("case_no") or dash, s.get("reporter") or dash,
            STATUS_JA.get(s.get("status"), dash), s.get("url") or dash))
    return "\n".join(rows)


def _replace_block(text, name, body):
    begin = "<!-- BEGIN GENERATED: %s -->" % name
    end = "<!-- END GENERATED: %s -->" % name
    i, j = text.find(begin), text.find(end)
    if i < 0 or j < 0 or j < i:
        raise ValueError("missing marker: " + name)
    return text[:i + len(begin)] + body + text[j:]


def render_readme(text, fc):
    text = _replace_block(text, "mermaid", "\n```mermaid\n" + mermaid(fc) + "\n```\n")
    return _replace_block(text, "sources", "\n" + sources_table(fc) + "\n")


def compare(result, expected):
    out = []
    got_path = [s["node"] for s in result["path"]]
    if got_path != expected["path"]:
        out.append("path: got %s, expected %s" % (got_path, expected["path"]))
    if result["terminal"] != expected["terminal"]:
        out.append("terminal: got %s, expected %s" % (result["terminal"], expected["terminal"]))
    got_c = sorted(c["node"] for c in result["contested"])
    if got_c != sorted(expected["contested"]):
        out.append("contested: got %s, expected %s" % (got_c, sorted(expected["contested"])))
    if result["flags"] != expected["flags"]:
        out.append("flags: got %s, expected %s" % (result["flags"], expected["flags"]))
    return out


def validate_case(case, fc, need_stub):
    if not isinstance(case, dict):
        return ["case must be a JSON object"]
    errs = []
    by = {n["id"]: n for n in fc["nodes"]}
    for k in ("id", "facts"):
        if not isinstance(case.get(k), str) or not case.get(k).strip():
            errs.append("%s must be a non-empty string" % k)
    exp = case.get("expected")
    if not isinstance(exp, dict):
        errs.append("expected must be an object")
    else:
        path = exp.get("path")
        if not isinstance(path, list) or not all(isinstance(x, str) and x in by for x in path):
            errs.append("expected.path must be a list of node ids")
        t = exp.get("terminal")
        if not isinstance(t, str) or by.get(t, {}).get("kind") != "terminal":
            errs.append("expected.terminal must be a terminal id")
        for k in ("contested", "flags"):
            v = exp.get(k)
            if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
                errs.append("expected.%s must be a list of strings" % k)
    if need_stub:
        sa = case.get("stub_answers")
        if not isinstance(sa, dict) or not all(
                isinstance(v, (int, float)) and not isinstance(v, bool) for v in sa.values()):
            errs.append("stub_answers must be an object of numbers")
    return errs


def _source_line(sid, s):
    head = " ".join(x for x in (s.get("court"), s.get("date"), s.get("type")) if x)
    parts = [x for x in (head, s.get("case_no"), s.get("reporter")) if x]
    return "  - %s: %s（%s） %s" % (sid, " ".join(parts), STATUS_JA.get(s.get("status"), "—"), s["url"])


def report(fc, result):
    by = {n["id"]: n for n in fc["nodes"]}
    term = by[result["terminal"]]
    lines = ["事例: %s（%s）" % (result.get("case", "—"), result.get("mode", "—")),
             "終点: " + result["terminal_label"],
             "  " + result["terminal_text"],
             "  条文: " + "、".join(term["statutes"]),
             "経路:"]
    for i, s in enumerate(result["path"], 1):
        lines.append("  %d. %s: p=%.2f %s → %s" % (
            i, by[s["node"]]["label"], s["p"], JA[s["decision"]], JA[s["taken"]]))
    lines.append("争いあり:" + ("" if result["contested"] else " なし"))
    for c in result["contested"]:
        n = by[c["node"]]
        alt = by[c["alternative"]]["label"]
        if c.get("alternative_flag"):
            alt += "（" + c["alternative_flag"] + "）"
        lines.append("  - %s（p=%.2f）: 「%s」と仮定して進んだ。反対なら → %s" % (
            n["label"], c["p"], JA[c["assumed"]], alt))
        lines.append("    条文: " + "、".join(n["statutes"]))
        lines.append("    注: " + n["note"])
        lines.append("    出典: " + "、".join(n["sources"]))
    if result["flags"]:
        lines.append("付記: " + "、".join(result["flags"]))
    seen = []
    for sids in result["citations"].values():
        for sid in sids:
            if sid not in seen:
                seen.append(sid)
    lines.append("出典:")
    for sid in seen:
        lines.append(_source_line(sid, fc["sources"][sid]))
    lines.append("注意: 本ツールは成否を判定しない。法的助言ではない。")
    return "\n".join(lines)


def backend(fc, args, case):
    if args.stub:
        return stub_ask(case["stub_answers"])
    if args.live:
        return jev_ask
    return make_nemotron_ask(fc, port=args.nemotron_port,
                             chunk_size=6 if args.nemotron_batch else 1)


def evaluate_case(fc, args, path):
    row = dict(case=os.path.basename(path), title="", terminal=None, expected_terminal=None,
               matched=False, mismatches=[], contested_count=0, contested_nodes=[], error=None)
    try:
        case = load(path)
        errors = validate_case(case, fc, args.stub)
        if errors:
            raise ValueError(", ".join(errors))
        row.update(case=case["id"], title=case.get("title", ""),
                   expected_terminal=case["expected"]["terminal"])
        result = run(fc, case["facts"], backend(fc, args, case))
        mismatches = compare(result, case["expected"])
        nodes = [item["node"] for item in result["contested"]]
        row.update(terminal=result["terminal"], matched=not mismatches, mismatches=mismatches,
                   contested_count=len(nodes), contested_nodes=nodes)
    except KeyError as e:
        row["error"] = "stub answer missing: %s" % e.args[0]
    except (OSError, ValueError, RuntimeError, OverflowError) as e:
        row["error"] = str(e)
    return row


def batch(fc, args):
    paths = []
    for target in args.targets or [os.path.join(HERE, "cases")]:
        if os.path.isdir(target):
            paths.extend(os.path.join(target, name) for name in sorted(os.listdir(target))
                         if name.endswith(".json"))
        else:
            paths.append(target)
    if not paths:
        print("No JSON cases found", file=sys.stderr)
        return 1 if args.stub else 3
    if args.live:
        print(LIVE_NOTICE, file=sys.stderr)
    rows = []
    progress = args.live or args.nemotron
    for i, path in enumerate(paths, 1):
        start = time.monotonic()
        row = evaluate_case(fc, args, path)
        rows.append(row)
        if progress:
            elapsed = time.monotonic() - start
            print(f"[{i}/{len(paths)}] {row['case']} -> {row['terminal'] or '-'} ({elapsed:.1f}s)",
                  file=sys.stderr, flush=True)
    total = len(rows)
    exact = sum(r["matched"] for r in rows)
    terminal = sum(r["terminal"] is not None and r["terminal"] == r["expected_terminal"]
                   for r in rows)
    contested = sum(r["contested_count"] for r in rows)
    errors = sum(r["error"] is not None for r in rows)
    summary = dict(total=total, exact_matches=exact, exact_rate=exact / total,
                   terminal_matches=terminal, terminal_rate=terminal / total,
                   contested_count=contested, errors=errors)
    if args.json:
        print(json.dumps(dict(summary=summary, cases=rows), ensure_ascii=False, indent=2))
    else:
        print("Case | Terminal | Expected | Contested | Result")
        for r in rows:
            detail = r["error"] or "; ".join(r["mismatches"]) or "OK"
            print(" | ".join([r["case"], r["terminal"] or "-", r["expected_terminal"] or "-",
                              str(r["contested_count"]), detail]))
        print(f"Total {total}  Exact {exact}/{total} ({exact/total:.1%})  "
              f"Terminal {terminal}/{total} ({terminal/total:.1%})  "
              f"Contested {contested}  Errors {errors}")
    if args.stub:
        return 0 if exact == total else 1
    return 3 if errors else 0


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="backslashreplace")
    ap = argparse.ArgumentParser(prog="theft_flow.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("mermaid")
    rd = sub.add_parser("readme")
    rd.add_argument("--check", action="store_true")
    rn = sub.add_parser("run")
    rn.add_argument("case")
    bt = sub.add_parser("batch")
    bt.add_argument("targets", nargs="*")
    for parser in (rn, bt):
        mode = parser.add_mutually_exclusive_group(required=True)
        mode.add_argument("--stub", action="store_true")
        mode.add_argument("--live", action="store_true")
        mode.add_argument("--nemotron", action="store_true")
        parser.add_argument("--nemotron-port", type=int)
        parser.add_argument("--nemotron-batch", action="store_true")
        parser.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if args.cmd == "validate":
        errs = validate(load())
        if errs:
            for e in errs:
                print(e, file=sys.stderr)
            return 1
        print("OK")
        return 0
    if args.cmd == "mermaid":
        print(mermaid(load()))
        return 0
    if args.cmd == "readme":
        fc = load()
        with open(README, encoding="utf-8") as f:
            text = f.read()
        try:
            new = render_readme(text, fc)
        except ValueError as e:
            print(str(e), file=sys.stderr)
            return 1
        if args.check:
            if new != text:
                print("README out of date", file=sys.stderr)
                return 1
            return 0
        with open(README, "w", encoding="utf-8") as f:
            f.write(new)
        return 0

    fc = load()
    errs = validate(fc)
    if errs:
        for e in errs:
            print(e, file=sys.stderr)
        return 1
    if args.cmd == "batch":
        return batch(fc, args)
    try:
        with open(args.case, encoding="utf-8") as f:
            case = json.load(f)
    except (OSError, ValueError) as e:
        print("case file error: %s: %s" % (os.path.basename(args.case), type(e).__name__),
              file=sys.stderr)
        return 2
    cerrs = validate_case(case, fc, args.stub)
    if cerrs:
        for e in cerrs:
            print("case invalid: " + e, file=sys.stderr)
        return 2
    if args.live:
        print(LIVE_NOTICE, file=sys.stderr)
    ask = backend(fc, args, case)
    try:
        result = run(fc, case["facts"], ask)
    except KeyError as e:
        print("stub answer missing: %s" % e.args[0], file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 3
    result["case"] = case["id"]
    result["mode"] = "live" if args.live else "nemotron" if args.nemotron else "stub"
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(report(fc, result))
    mismatches = compare(result, case["expected"])
    if not args.stub:
        for m in mismatches:
            print("参考（不一致）: " + m, file=sys.stderr)
        return 0
    for m in mismatches:
        print(m, file=sys.stderr)
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
