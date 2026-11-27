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

ALLOWED = {"argparse", "ast", "io", "json", "os", "re", "subprocess", "sys", "tempfile", "unittest", "theft_flow"}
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
