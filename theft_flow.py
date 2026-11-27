#!/usr/bin/env python3
"""Thought-experiment flowchart runner for Penal Code art. 235 (theft). Stdlib only."""
import argparse
import json
import os
import subprocess
import sys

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
LIVE_NOTICE = "注意: 事実テキストは Jev の外部APIへ送信されます。架空の事実だけを使ってください。"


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
            contested.append({"node": nid, "p": p, "assumed": taken, "alternative": node[other]})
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


def jev_ask(state, node):
    req = {"state": state, "questions": [{"id": node["id"], "type": "noul",
                                          "instructions": node["question"],
                                          "criteria": node["criteria"]}]}
    proc = subprocess.run(JEV_CMD, input=json.dumps(req, ensure_ascii=False),
                          capture_output=True, text=True, timeout=JEV_TIMEOUT)
    try:
        out = json.loads(proc.stdout or "{}")
    except ValueError:
        out = {}
    if proc.returncode != 0 or "error" in out:
        code = out.get("error", "exit %s" % proc.returncode) if isinstance(out, dict) else "bad_output"
        raise RuntimeError("jev: " + str(code))
    try:
        p = float(out["answers"][node["id"]]["noul"])
    except (KeyError, TypeError, ValueError):
        raise RuntimeError("jev: bad_output")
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


def main(argv=None):
    ap = argparse.ArgumentParser(prog="theft_flow.py")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("validate")
    sub.add_parser("mermaid")
    rd = sub.add_parser("readme")
    rd.add_argument("--check", action="store_true")
    rn = sub.add_parser("run")
    rn.add_argument("case")
    mode = rn.add_mutually_exclusive_group(required=True)
    mode.add_argument("--stub", action="store_true")
    mode.add_argument("--live", action="store_true")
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
    with open(args.case, encoding="utf-8") as f:
        case = json.load(f)
    if args.live:
        print(LIVE_NOTICE, file=sys.stderr)
        ask = jev_ask
    else:
        ask = stub_ask(case["stub_answers"])
    try:
        result = run(fc, case["facts"], ask)
    except KeyError as e:
        print("stub answer missing: %s" % e.args[0], file=sys.stderr)
        return 2
    except RuntimeError as e:
        print(str(e), file=sys.stderr)
        return 3
    result["case"] = case["id"]
    result["mode"] = "live" if args.live else "stub"
    print(json.dumps(result, ensure_ascii=False, indent=2))
    mismatches = compare(result, case["expected"])
    if args.live:
        for m in mismatches:
            print("参考（不一致）: " + m, file=sys.stderr)
        return 0
    for m in mismatches:
        print(m, file=sys.stderr)
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
