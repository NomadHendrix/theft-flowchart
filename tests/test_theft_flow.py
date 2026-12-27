import ast
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import unittest.mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import theft_flow as tf  # noqa: E402

ALLOWED = {"http", "math", "argparse", "ast", "io", "json", "os", "re", "subprocess", "sys", "tempfile", "time", "unittest", "theft_flow"}
EMAIL_RE = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
SECRET_RE = r"api[_-]?key\s*[:=]|sk-[A-Za-z0-9]{16}|" + "/" + "Users" + "/"


def _copy(obj):
    return json.loads(json.dumps(obj))


def _cases():
    out = []
    for name in sorted(os.listdir(os.path.join(ROOT, "cases"))):
        if name.endswith(".json"):
            with open(os.path.join(ROOT, "cases", name), encoding="utf-8") as f:
                out.append(json.load(f))
    return out


class TheftFlowTests(unittest.TestCase):
    def setUp(self):
        self.fc = tf.load()

    def test_flowchart_valid(self):
        self.assertEqual(tf.validate(tf.load()), [])

    def test_decide_boundaries(self):
        th = self.fc["thresholds"]
        self.assertEqual(tf.decide(0.75, th), "yes")
        self.assertEqual(tf.decide(0.25, th), "no")
        self.assertEqual(tf.decide(0.7499, th), "contested")
        self.assertEqual(tf.decide(0.2501, th), "contested")
        self.assertEqual(tf.decide(0.5, th), "contested")

    def test_contested_records_alternative(self):
        with open(os.path.join(ROOT, "cases", "c02_bench.json"), encoding="utf-8") as f:
            c = json.load(f)
        r = tf.run(self.fc, c["facts"], tf.stub_ask(c["stub_answers"]))
        self.assertEqual(r["contested"], [{"node": "possessed_by_other", "p": 0.55,
                                           "assumed": "yes", "alternative": "actor_possessed",
                                           "alternative_flag": None}])
        self.assertIs(r["conditional"], True)

    def test_all_cases_match_expected(self):
        cases = _cases()
        self.assertTrue(cases)
        for c in cases:
            with self.subTest(case=c["id"]):
                r = tf.run(self.fc, c["facts"], tf.stub_ask(c["stub_answers"]))
                self.assertEqual(tf.compare(r, c["expected"]), [])

    def test_stub_never_calls_jev(self):
        with open(os.path.join(ROOT, "cases", "c01_shoplifting.json"), encoding="utf-8") as f:
            c = json.load(f)
        with unittest.mock.patch("subprocess.run", side_effect=AssertionError):
            tf.run(self.fc, c["facts"], tf.stub_ask(c["stub_answers"]))

    def test_jev_ask_request_and_parse(self):
        node = [n for n in self.fc["nodes"] if n["id"] == "zaibutsu"][0]
        proc = unittest.mock.Mock(returncode=0,
                                  stdout='{"answers":{"zaibutsu":{"type":"noul","noul":0.8}}}')
        with unittest.mock.patch("subprocess.run", return_value=proc) as run:
            self.assertEqual(tf.jev_ask("state", node), 0.8)
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["jev", "ask"])
        self.assertEqual(kwargs["encoding"], "utf-8")
        req = json.loads(kwargs["input"])
        self.assertEqual(len(req["questions"]), 1)
        q = req["questions"][0]
        self.assertEqual(q["id"], "zaibutsu")
        self.assertEqual(q["type"], "noul")
        self.assertEqual(q["instructions"], node["question"])

    def test_jev_ask_error(self):
        node = [n for n in self.fc["nodes"] if n["id"] == "zaibutsu"][0]
        proc = unittest.mock.Mock(returncode=2, stdout='{"error":"auth_failed"}')
        with unittest.mock.patch("subprocess.run", return_value=proc):
            with self.assertRaises(RuntimeError):
                tf.jev_ask("state", node)

    def test_validate_rejects_bad(self):
        bad_dangling = _copy(self.fc)
        for n in bad_dangling["nodes"]:
            if n["id"] == "not_realty":
                n["yes"] = "no_such_node"
        bad_cycle = _copy(self.fc)
        for n in bad_cycle["nodes"]:
            if n["id"] == "relative_other":
                n["no"] = "zaibutsu"
        bad_source = _copy(self.fc)
        bad_source["nodes"][0]["sources"] = ["S_NOPE"]
        for name, fc in (("dangling", bad_dangling), ("cycle", bad_cycle), ("source", bad_source)):
            with self.subTest(case=name):
                self.assertTrue(tf.validate(fc))

    def test_mermaid(self):
        m = tf.mermaid(self.fc)
        self.assertTrue(m.startswith("flowchart TD"))
        for n in self.fc["nodes"]:
            self.assertIn(n["id"], m)
        self.assertIn("-->|はい|", m)
        self.assertIn("-->|いいえ|", m)
        fc = _copy(self.fc)
        fc["nodes"][0]["label"] = 'a"b'
        self.assertIn("a#quot;b", tf.mermaid(fc))

    def test_readme_in_sync(self):
        with open(tf.README, encoding="utf-8") as f:
            readme_text = f.read()
        self.assertEqual(tf.render_readme(readme_text, self.fc), readme_text)

    @unittest.mock.patch("theft_flow.http.client.HTTPConnection")
    def test_nemotron_success(self, connection):
        node = tf.load()["nodes"][0]
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.return_value = json.dumps({"model": "decision",
                                                 "answers": {node["id"]: {"noul": 0.8}}})
        with unittest.mock.patch.dict(os.environ, {"THEFT_NEMOTRON_PORT": "1234"}):
            self.assertEqual(tf.nemotron_ask("facts", node), 0.8)
        self.assertEqual(connection.call_args.args, ("127.0.0.1", 1234))
        call = connection.return_value.request.call_args
        self.assertEqual(call.args, ("POST", "/v1/systemone"))
        self.assertEqual(json.loads(call.kwargs["body"]), {
            "model": "decision", "state": {"evidence": "facts"},
            "questions": {node["id"]: {"type": "noul", "instructions": node["question"],
                                       "criteria": node["criteria"]}}})

    @unittest.mock.patch("theft_flow.http.client.HTTPConnection")
    def test_nemotron_errors(self, connection):
        node = tf.load()["nodes"][0]
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 503
        with self.assertRaisesRegex(RuntimeError, "^nemotron: HTTP 503"):
            tf.nemotron_ask("facts", node)
        response.status = 200
        for value in (-1, 1.1, float("nan"), True, "0.8"):
            response.read.return_value = json.dumps({"model": "decision",
                                                     "answers": {node["id"]: {"noul": value}}})
            with self.subTest(value=value), self.assertRaisesRegex(RuntimeError, "^nemotron:"):
                tf.nemotron_ask("facts", node)
        for error in (ConnectionRefusedError, TimeoutError):
            conn.request.side_effect = error
            with self.subTest(error=error), self.assertRaisesRegex(RuntimeError, "^nemotron:"):
                tf.nemotron_ask("facts", node)

    @unittest.mock.patch("theft_flow.http.client.HTTPConnection")
    def test_nemotron_ask_batch_chunks(self, connection):
        qnodes = [n for n in self.fc["nodes"] if n["kind"] == "question"]
        chunks = [qnodes[i:i + 6] for i in range(0, len(qnodes), 6)]
        payloads = []
        for chunk in chunks:
            answers = {n["id"]: {"noul": 0.25} for n in chunk}
            payloads.append(json.dumps({"model": "decision", "answers": answers}).encode())
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.read.side_effect = payloads

        out = tf.nemotron_ask_batch(self.fc, "facts", host="localhost", port="9999")
        self.assertEqual(out, {n["id"]: 0.25 for n in qnodes})
        self.assertEqual(len(out), len(qnodes))
        self.assertTrue(all(type(v) is float for v in out.values()))
        self.assertEqual(connection.call_count, len(chunks))
        for call in connection.call_args_list:
            self.assertEqual(call.args, ("localhost", 9999))
            self.assertEqual(call.kwargs, {"timeout": 60})
        requests = conn.request.call_args_list
        self.assertEqual(len(requests), len(chunks))
        for call, chunk in zip(requests, chunks):
            self.assertEqual(call.args, ("POST", "/v1/systemone"))
            self.assertEqual(json.loads(call.kwargs["body"]), {
                "model": "decision", "state": {"evidence": "facts"},
                "questions": {n["id"]: {"type": "noul", "instructions": n["question"],
                                        "criteria": n["criteria"]} for n in chunk}})
        self.assertEqual(conn.close.call_count, len(chunks))

    @unittest.mock.patch("theft_flow.http.client.HTTPConnection")
    def test_nemotron_ask_batch_errors(self, connection):
        conn = connection.return_value
        response = conn.getresponse.return_value
        qnodes = [n for n in self.fc["nodes"] if n["kind"] == "question"]
        chunk_ids = [n["id"] for n in qnodes[:6]]

        response.status = 502
        with self.assertRaisesRegex(RuntimeError, "^nemotron: HTTP 502"):
            tf.nemotron_ask_batch(self.fc, "facts")

        response.status = 200
        bad_payloads = [
            {"model": "other", "answers": {}},
            {"model": "decision", "answers": {}},
            {"model": "decision", "answers": {nid: {"noul": 0.5} for nid in chunk_ids[:-1]}},
        ]
        for bad in (-0.1, 1.5, float("inf"), float("nan"), True, "0.5", None):
            answers = {nid: {"noul": 0.5} for nid in chunk_ids}
            answers[chunk_ids[0]] = {"noul": bad}
            bad_payloads.append({"model": "decision", "answers": answers})
        for payload in bad_payloads:
            response.read.return_value = json.dumps(payload)
            with self.subTest(payload=str(payload)[:40]), self.assertRaisesRegex(RuntimeError, "^nemotron:"):
                tf.nemotron_ask_batch(self.fc, "facts")

        response.read.return_value = "not json"
        with self.assertRaisesRegex(RuntimeError, "^nemotron:"):
            tf.nemotron_ask_batch(self.fc, "facts")
        conn.request.side_effect = TimeoutError()
        with self.assertRaisesRegex(RuntimeError, "^nemotron:"):
            tf.nemotron_ask_batch(self.fc, "facts")

    def test_make_nemotron_ask_caches(self):
        qnodes = [n for n in self.fc["nodes"] if n["kind"] == "question"]
        answers = {n["id"]: 0.75 for n in qnodes}
        with unittest.mock.patch("theft_flow.nemotron_ask_batch",
                                 return_value=answers) as batch:
            ask = tf.make_nemotron_ask(self.fc, port=1234, chunk_size=6)
            for node in qnodes[:10]:
                self.assertEqual(ask("state-a", node), 0.75)
            self.assertEqual(batch.call_count, 1)
            self.assertEqual(batch.call_args.args, (self.fc, "state-a"))
            self.assertEqual(batch.call_args.kwargs,
                             {"host": "127.0.0.1", "port": 1234, "chunk_size": 6})
            self.assertEqual(ask("state-b", qnodes[0]), 0.75)
            self.assertEqual(batch.call_count, 2)

    @unittest.mock.patch("theft_flow.http.client.HTTPConnection")
    def test_make_nemotron_ask_default_lazy_calls_once_per_visited_node(self, connection):
        with open(os.path.join(ROOT, "cases", "c03_lost_wallet.json"), encoding="utf-8") as f:
            case = json.load(f)
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 200

        def read():
            req = json.loads(conn.request.call_args.kwargs["body"])
            nid = next(iter(req["questions"]))
            return json.dumps({"model": "decision",
                               "answers": {nid: {"noul": case["stub_answers"][nid]}}})
        response.read.side_effect = read

        ask = tf.make_nemotron_ask(self.fc, port=1234)
        result = tf.run(self.fc, case["facts"], ask)
        self.assertEqual(tf.compare(result, case["expected"]), [])
        requested = [next(iter(json.loads(call.kwargs["body"])["questions"]))
                     for call in conn.request.call_args_list]
        self.assertEqual(requested, case["expected"]["path"])
        self.assertEqual(len(requested), len(set(requested)))
        self.assertEqual(conn.request.call_count, len(case["expected"]["path"]))
        self.assertEqual(connection.call_count, 1)
        state = self.fc["state_template"].format(facts=case["facts"])
        ask(state, self.fc["nodes"][0])
        self.assertEqual(conn.request.call_count, len(case["expected"]["path"]))

    def test_nemotron_wiring_and_progress(self):
        by_state = {self.fc["state_template"].format(facts=c["facts"]): c["stub_answers"]
                    for c in _cases()}

        def fake_batch(fc, state, **kwargs):
            return {k: float(v) for k, v in by_state[state].items()}

        with unittest.mock.patch("theft_flow.nemotron_ask_batch", side_effect=fake_batch) as batch:
            with unittest.mock.patch("sys.stdout", new_callable=io.StringIO) as out, \
                    unittest.mock.patch("sys.stderr", new_callable=io.StringIO) as err:
                self.assertEqual(tf.main(["batch", "--nemotron", "--nemotron-batch"]), 0)
            lines = [line for line in err.getvalue().splitlines() if line.startswith("[")]
            self.assertEqual(len(lines), 9)
            self.assertTrue(lines[0].startswith("[1/9] c01 -> "))
            self.assertIn("Exact 9/9", out.getvalue())
            self.assertGreater(batch.call_count, 0)
            self.assertLessEqual(batch.call_count, 9 * 4)

        with unittest.mock.patch("sys.stdout", new_callable=io.StringIO), \
                unittest.mock.patch("sys.stderr", new_callable=io.StringIO) as err:
            self.assertEqual(tf.main(["batch", "--stub"]), 0)
        self.assertEqual(err.getvalue(), "")

    def test_batch_text(self):
        with unittest.mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(tf.main(["batch", "--stub"]), 0)
        self.assertIn("Exact 9/9", out.getvalue())
        self.assertIn("Terminal 9/9", out.getvalue())

    def test_batch_json(self):
        with unittest.mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            self.assertEqual(tf.main(["batch", "--stub", "--json"]), 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["summary"]["total"], 9)
        self.assertEqual(data["summary"]["exact_matches"], 9)
        self.assertEqual([r["case"] for r in data["cases"]], [c["id"] for c in _cases()])
        self.assertTrue(all(r["matched"] for r in data["cases"]))

    def test_stdlib_imports_only(self):
        for path in (os.path.join(ROOT, "theft_flow.py"),
                     os.path.join(ROOT, "tests", "test_theft_flow.py")):
            with open(path, encoding="utf-8") as f:
                tree = ast.parse(f.read())
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name for a in node.names]
                elif isinstance(node, ast.ImportFrom):
                    names = [node.module or ""]
                for name in names:
                    with self.subTest(file=os.path.basename(path), module=name):
                        self.assertIn(name.split(".")[0], ALLOWED)

    def test_no_personal_data_or_secrets(self):
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = [d for d in dirnames if d not in (".git", "__pycache__")]
            for fn in filenames:
                path = os.path.join(dirpath, fn)
                try:
                    with open(path, encoding="utf-8") as f:
                        text = f.read()
                except UnicodeDecodeError:
                    continue
                with self.subTest(file=fn):
                    if fn != "PLAN.md":
                        self.assertIsNone(re.search(EMAIL_RE, text))
                    self.assertIsNone(re.search(SECRET_RE, text, re.IGNORECASE))

    def test_sources_shape(self):
        for sid, s in self.fc["sources"].items():
            with self.subTest(source=sid):
                self.assertTrue(s["url"].startswith("https://"))
                if s["status"] == "secondary" and s["reporter"] is not None:
                    self.assertIn("未照合", s["reporter"])

    def _c01(self):
        with open(os.path.join(ROOT, "cases", "c01_shoplifting.json"), encoding="utf-8") as f:
            return json.load(f)

    def test_contested_shared_target_keeps_flag(self):
        c = self._c01()
        answers = _copy(c["stub_answers"])
        answers["taking_completed"] = 0.5
        r = tf.run(self.fc, c["facts"], tf.stub_ask(answers))
        self.assertEqual(r["contested"], [{"node": "taking_completed", "p": 0.5, "assumed": "yes",
                                           "alternative": "knowledge",
                                           "alternative_flag": "未遂（243条・43条）"}])
        self.assertEqual(r["flags"], [])
        answers = _copy(c["stub_answers"])
        answers["diminished"] = 0.5
        r = tf.run(self.fc, c["facts"], tf.stub_ask(answers))
        self.assertEqual(r["contested"][0]["assumed"], "no")
        self.assertEqual(r["contested"][0]["alternative_flag"], "心神耗弱（39条2項・必要的減軽）")
        self.assertEqual(r["flags"], [])
        self.assertIn("心神耗弱（39条2項・必要的減軽）", tf.report(self.fc, r))

    def test_jev_ask_failures(self):
        node = [n for n in self.fc["nodes"] if n["id"] == "zaibutsu"][0]
        rows = [
            (unittest.mock.Mock(side_effect=subprocess.TimeoutExpired(cmd=["jev", "ask"], timeout=120)),
             "jev: timeout"),
            (unittest.mock.Mock(side_effect=FileNotFoundError()), "jev: not_found"),
            (unittest.mock.Mock(return_value=unittest.mock.Mock(returncode=0, stdout="[1, 2]")),
             "jev: bad_output"),
            (unittest.mock.Mock(return_value=unittest.mock.Mock(returncode=1, stdout="[]")),
             "jev: exit 1"),
            (unittest.mock.Mock(return_value=unittest.mock.Mock(
                returncode=0, stdout='{"answers":{"zaibutsu":{"noul":true}}}')), "jev: bad_output"),
            (unittest.mock.Mock(return_value=unittest.mock.Mock(
                returncode=0, stdout='{"answers":{"zaibutsu":{"noul":"0.9"}}}')), "jev: bad_output"),
            (unittest.mock.Mock(return_value=unittest.mock.Mock(
                returncode=0, stdout='{"answers":{"zaibutsu":{"noul":1.5}}}')), "jev: out_of_range"),
            (unittest.mock.Mock(return_value=unittest.mock.Mock(
                returncode=2, stdout='{"error":"x y/z"}')), "jev: error"),
        ]
        for i, (mock_run, expected) in enumerate(rows):
            with self.subTest(row=i):
                with unittest.mock.patch("subprocess.run", mock_run):
                    with self.assertRaises(RuntimeError) as cm:
                        tf.jev_ask("state", node)
                    self.assertEqual(str(cm.exception), expected)

    def test_case_validation(self):
        c = self._c01()
        self.assertTrue(tf.validate_case([], self.fc, True))
        no_stub = _copy(c)
        del no_stub["stub_answers"]
        self.assertTrue(tf.validate_case(no_stub, self.fc, True))
        self.assertEqual(tf.validate_case(no_stub, self.fc, False), [])
        bad_term = _copy(c)
        bad_term["expected"]["terminal"] = "zaibutsu"
        self.assertTrue(tf.validate_case(bad_term, self.fc, True))
        nofacts = _copy(c)
        del nofacts["facts"]
        noexp = _copy(c)
        del noexp["expected"]
        with tempfile.TemporaryDirectory() as d:
            paths = {}
            for name, text in (("bad.json", "{"),
                               ("nofacts.json", json.dumps(nofacts, ensure_ascii=False)),
                               ("noexp.json", json.dumps(noexp, ensure_ascii=False))):
                paths[name] = os.path.join(d, name)
                with open(paths[name], "w", encoding="utf-8") as f:
                    f.write(text)
            paths["missing.json"] = os.path.join(d, "missing.json")
            for name, path in sorted(paths.items()):
                with self.subTest(file=name):
                    with unittest.mock.patch("sys.stderr", new_callable=io.StringIO):
                        self.assertEqual(tf.main(["run", path, "--stub"]), 2)
            with unittest.mock.patch("subprocess.run", side_effect=AssertionError):
                with unittest.mock.patch("sys.stderr", new_callable=io.StringIO):
                    self.assertEqual(tf.main(["run", paths["nofacts.json"], "--live"]), 2)

    def test_report_text(self):
        with open(os.path.join(ROOT, "cases", "c02_bench.json"), encoding="utf-8") as f:
            c = json.load(f)
        r = tf.run(self.fc, c["facts"], tf.stub_ask(c["stub_answers"]))
        r["case"] = "c02"
        r["mode"] = "stub"
        text = tf.report(self.fc, r)
        note = [n["note"] for n in self.fc["nodes"] if n["id"] == "possessed_by_other"][0]
        for s in ("争いあり:", "他人の占有下か", "刑法254条",
                  "https://www.courts.go.jp/hanrei/50088/detail2/index.html", note):
            self.assertIn(s, text)
        self.assertNotIn("有罪", text)
        self.assertNotIn("無罪", text)


if __name__ == "__main__":
    unittest.main()
