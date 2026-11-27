# PLAN: theft-flowchart (Jev 駆動の窃盗罪フローチャート)

Stage: PLAN (Opus). Implementer: Do lane (Haiku). Checker: Check lane (Sonnet).
Written 2026-11-27. The implementer makes **no legal or design decisions**: every Japanese string, node, edge,
threshold, citation and case below is final. Copy them verbatim. If something here looks wrong, stop and report;
do not "fix" law text.

Round 2 (ACT, 2026-11-27): §12 lists the round-2 fixes. Sections 1, 2, 4, 6 and 10 below are already updated to
the round-2 state; §5, §7, §8 and §9 are amended by §12 where §12 says so. Where they differ, §12 wins.

## 0. Goal

A tiny local repository that expresses 刑法235条（窃盗）as a flowchart. Each judgment node is a Jev `noul`
question (probability that a proposition is true). Probabilities between the thresholds are reported as
**争いあり** with the branch that would follow if the point were decided the other way, plus statute and case
citations. The tool never says "有罪/無罪"; terminals are "検討経路の終点" or exits to other offences.

Thought experiment only. Local git only: no remote, no push, no publishing.

## 1. Verified legal sources (done in PLAN; implementer copies, does not re-research)

Statute text was read from the e-Gov law API on 2026-11-27
(`https://laws.e-gov.go.jp/api/1/lawdata/140AC0000000045`, 刑法 明治四十年法律第四十五号). Current text uses
拘禁刑 (e.g. 235条「十年以下の拘禁刑又は五十万円以下の罰金」; 9条 主刑に拘禁刑). 拘禁刑 was created by
刑法等の一部を改正する法律（令和4年法律第67号）and introduced 2025-06-01 (法務省:
`https://www.moj.go.jp/KANBOU/KOHOSHI/no89/3.html`).

Case citations: `primary` = checked on the court's own page (courts.go.jp 裁判例検索 detail page shows
事件番号・法廷・種別・判例集). `secondary` = court/date/holding seen only on a secondary site; reporter not
matched to the original.

| id | court / date / type | 事件番号 | reporter | status | url |
|---|---|---|---|---|---|
| C_H16_0825 | 最高裁第三小法廷 平成16年8月25日 決定 | 平成16(あ)882 | 刑集58巻6号515頁 | primary | https://www.courts.go.jp/hanrei/50088/detail2/index.html |
| C_H01_0707 | 最高裁第三小法廷 平成元年7月7日 決定 | 昭和59(あ)1168 | 刑集43巻7号607頁 | primary | https://www.courts.go.jp/hanrei/50313/detail2/index.html |
| C_S26_0713 | 最高裁第二小法廷 昭和26年7月13日 判決 | 昭和26(れ)347 | 刑集5巻8号1437頁 | primary | https://www.courts.go.jp/hanrei/56799/detail2/index.html |
| C_S55_1030 | 最高裁第二小法廷 昭和55年10月30日 決定 | 昭和55(あ)1081 | 刑集34巻5号357頁 | primary | https://www.courts.go.jp/hanrei/50215/detail2/index.html |
| C_H16_1130 | 最高裁第二小法廷 平成16年11月30日 決定 | 平成16(あ)761 | 刑集58巻8号1005頁 | primary | https://www.courts.go.jp/hanrei/50087/detail2/index.html |
| C_S40_0309 | 最高裁第二小法廷 昭和40年3月9日 決定 | 昭和39(あ)2131 | 刑集19巻2号69頁 | primary | https://www.courts.go.jp/hanrei/51760/detail2/index.html |
| C_H20_0218 | 最高裁第一小法廷 平成20年2月18日 決定 | 平成19(あ)1230 | 刑集62巻2号37頁 | primary | https://www.courts.go.jp/hanrei/35770/detail2/index.html |
| C_T04_0521 | 大審院 大正4年5月21日 判決 | (不明) | 刑録21輯663頁（二次資料の記載。原典未照合） | secondary | https://hdl.handle.net/2115/91417 |
| C_H06_0719 | 最高裁第二小法廷 平成6年7月19日 決定 | (不明) | 未検証 | secondary | https://law-lib.jp/subjects/3/precedents/1290 |

C_T04_0521 (round 2): the law-lib page originally cited did not show the reporter. The reporter
「刑録21輯663頁」 is now taken from 小棚木公貴「刑事判例研究」北大法学論集74巻4・5・6号（2024）633–673頁
(HUSCAP, `https://hdl.handle.net/2115/91417`), which cites 「大審院大正４年５月21日・刑録21輯663頁」 for the
definition of 不法領得の意思 (text extracted and checked 2026-11-27). Still `secondary`: the original 刑録 was not seen.

C_H06_0719 (round 2): the holding (244条1項 requires the kinship relation with both owner and possessor) was
re-confirmed on secondary sources 2026-11-27; no courts.go.jp page and no reporter was confirmed, so it stays
`secondary` with `case_no`/`reporter` null. No source found in round 2 decides the **mixed** case (one relation of
the 244条1項 kind, the other of the 244条2項 kind); the flowchart therefore routes it to an explicit unresolved
terminal (`relative_mixed` → `T_KIN_MIXED`) instead of to plain theft, and states no conclusion.

Deliberately **omitted** (could not be verified on the web in PLAN): 最判昭和32年11月8日（バス待ち写真機）,
大判明治36年5月21日（電気窃盗）. Do not add them, or any other case.

## 2. Exact file list (nothing else)

```
theft-flowchart/   (repo root: ~/Developer/theft-flowchart)
  PLAN.md                 (this file; tracked; the Do lane does not edit it)
  README.md               (Japanese; two generated blocks)
  REFERENCES.md           (already written; verified prior work. Do not edit)
  flowchart.json          (single source of truth; verbatim from §4)
  theft_flow.py           (CLI + library, stdlib only)
  cases/c01_shoplifting.json
  cases/c02_bench.json
  cases/c03_lost_wallet.json
  cases/c04_bicycle_joyride.json
  cases/c05_sibling.json
  cases/c06_deception.json
  cases/c07_attempt.json
  cases/c08_under14.json
  cases/c09_mixed_kin.json   (round 2)
  tests/test_theft_flow.py
  .gitignore              (exactly: "__pycache__/\n*.pyc\n")
```

No LICENSE file (the user decides; README suggests options). No requirements file. No other scripts.

## 3. flowchart.json schema

Top-level object, keys in this order:

- `schema_version`: `1`
- `title`: string
- `as_of`: `"2026-11-27"`
- `start`: node id of the first question
- `thresholds`: `{"yes_min": 0.75, "no_max": 0.25}`. Decision rule: `p >= yes_min` → `"yes"`;
  `p <= no_max` → `"no"`; otherwise `"contested"` (争いあり).
- `state_template`: string with exactly one `{facts}` placeholder (Python `str.format`).
- `nodes`: array. Each element is either
  - question: `{"id", "kind": "question", "label", "question", "criteria": {"true", "false"}, "yes", "no",
    "if_contested": "yes"|"no", "statutes": [str], "sources": [source id], "note": str, "flags"?: {"yes"|"no": str}}`
  - terminal: `{"id", "kind": "terminal", "category": "path_end"|"exit"|"not_established"|"special",
    "label", "text", "statutes": [str], "sources": [source id]}`
- `sources`: object, source id → `{"court", "date", "type", "case_no", "reporter", "status", "url", "summary"}`;
  `status` ∈ `primary|secondary|statute`; `case_no`/`reporter` may be `null`.

Semantics: `yes`/`no` are target node ids. When a node is contested, the runner follows `if_contested`,
records the node as contested together with the *other* branch's target as `alternative`. `flags` adds the
given string to the run's flag list when that branch is taken (including when taken by `if_contested`).

## 4. flowchart.json (copy verbatim)

```json
{
  "schema_version": 1,
  "title": "刑法235条 窃盗罪 検討フローチャート（思考実験）",
  "as_of": "2026-11-27",
  "start": "zaibutsu",
  "thresholds": {"yes_min": 0.75, "no_max": 0.25},
  "state_template": "以下は架空の事例である。日本の刑法（2026年11月時点）の窃盗罪を検討する一段階として、問いの命題がこの事実関係の下で成り立つ確率を答えよ。事実に書かれていない事情は補わない。判例上も評価が分かれうる場合や、判断に必要な事実が不足する場合は0.5に近い値にする。\n\n事実:\n{facts}",
  "nodes": [
    {"id": "zaibutsu", "kind": "question", "label": "財物か（有体物・電気）",
     "question": "取得の対象は有体物（固体・液体・気体）又は電気であり、単なる財産上の利益やサービスではない",
     "criteria": {"true": "有体物又は電気である", "false": "財産上の利益など、有体物でも電気でもない"},
     "yes": "not_realty", "no": "T_NOT_ZAIBUTSU", "if_contested": "yes",
     "statutes": ["刑法235条", "刑法245条"], "sources": ["S_EGOV"],
     "note": "245条により、窃盗及び強盗の罪の章では電気は財物とみなされる。"},
    {"id": "not_realty", "kind": "question", "label": "動産か（不動産でない）",
     "question": "取得の対象は動産又は電気であり、土地や建物などの不動産ではない",
     "criteria": {"true": "動産又は電気である", "false": "不動産である"},
     "yes": "owned_by_other", "no": "X_235_2", "if_contested": "yes",
     "statutes": ["刑法235条", "刑法235条の2"], "sources": ["S_EGOV"],
     "note": "不動産の場合は不動産侵奪罪（235条の2）の問題となる。"},
    {"id": "owned_by_other", "kind": "question", "label": "他人の所有物か",
     "question": "その物は行為者以外の者が所有する物である",
     "criteria": {"true": "行為者以外の者の所有物である", "false": "行為者自身の物、又は誰の所有物でもない"},
     "yes": "possessed_by_other", "no": "own_but_possessed", "if_contested": "yes",
     "statutes": ["刑法235条"], "sources": ["S_EGOV"],
     "note": "「他人の」財物であること。"},
    {"id": "own_but_possessed", "kind": "question", "label": "自己の物だが他人が占有（242条）",
     "question": "その物は行為者自身の所有物であるが、他人が占有しているか、又は公務所の命令により他人が看守している",
     "criteria": {"true": "242条により他人の財物とみなされる状況である", "false": "そのような状況ではない"},
     "yes": "robbery_means", "no": "T_OWN_PROPERTY", "if_contested": "yes",
     "statutes": ["刑法242条"], "sources": ["S_EGOV", "C_H01_0707"],
     "note": "判例は、所有権を取得した貸主が借主の事実上の支配内にある自動車を無断で引き揚げた行為に窃盗罪を認めた（C_H01_0707）。"},
    {"id": "possessed_by_other", "kind": "question", "label": "他人の占有下か",
     "question": "取得の時点で、行為者以外の者がその物を事実上支配（占有）していた。置き忘れの直後で、被害者の支配がなお時間的・場所的に及んでいる場合を含む",
     "criteria": {"true": "他人の占有下にあった", "false": "誰の占有下にもなかった、又は行為者自身が占有していた"},
     "yes": "robbery_means", "no": "actor_possessed", "if_contested": "yes",
     "statutes": ["刑法235条", "刑法254条"], "sources": ["C_H16_0825"],
     "note": "公園のベンチに置き忘れたポシェットについて、被害者が約27m離れた時点では占有はなお失われていないとした判例がある（C_H16_0825）。占有が否定されれば遺失物等横領罪（254条）の問題となる。"},
    {"id": "actor_possessed", "kind": "question", "label": "行為者自身が占有していたか",
     "question": "取得の時点で、その物は行為者自身が（委託を受けるなどして）占有していた",
     "criteria": {"true": "行為者が占有していた", "false": "行為者も占有しておらず、占有を離れた物であった"},
     "yes": "X_252", "no": "X_254", "if_contested": "no",
     "statutes": ["刑法252条", "刑法253条", "刑法254条"], "sources": ["S_EGOV"],
     "note": "自己の占有する他人の物は横領罪、占有を離れた他人の物は遺失物等横領罪の問題となる。"},
    {"id": "robbery_means", "kind": "question", "label": "暴行・脅迫による取得か",
     "question": "行為者は、相手方の反抗を抑圧するに足りる暴行又は脅迫を用いて物を取得した",
     "criteria": {"true": "暴行又は脅迫を手段として取得した", "false": "暴行・脅迫を手段としていない"},
     "yes": "X_236", "no": "fraud_means", "if_contested": "no",
     "statutes": ["刑法236条", "刑法238条"], "sources": ["S_EGOV"],
     "note": "強盗罪（236条）の問題となる。窃盗後に取り返しの防止や逮捕の回避のため暴行・脅迫をした場合は事後強盗（238条）。"},
    {"id": "fraud_means", "kind": "question", "label": "欺罔による交付か",
     "question": "行為者は人を欺き、その錯誤に基づく相手方の意思による交付（処分行為）によって物を取得した",
     "criteria": {"true": "欺かれた相手方の交付によって取得した", "false": "相手方の交付によらずに取得した"},
     "yes": "X_246", "no": "taking_started", "if_contested": "no",
     "statutes": ["刑法246条"], "sources": ["S_EGOV"],
     "note": "交付（処分行為）があれば詐欺罪（246条）の問題となる。占有者の意思に反する移転なら窃取。"},
    {"id": "taking_started", "kind": "question", "label": "窃取に着手したか",
     "question": "行為者は、占有者の意思に反してその物の占有を自己又は第三者に移す行為に着手した",
     "criteria": {"true": "実行の着手がある", "false": "準備や下見の段階にとどまる"},
     "yes": "taking_completed", "no": "T_NOT_STARTED", "if_contested": "yes",
     "statutes": ["刑法43条", "刑法243条"], "sources": ["S_EGOV", "C_S40_0309"],
     "note": "夜間に電気器具店内へ侵入し、なるべく現金を盗ろうとして煙草売場の方へ行きかけた時点で窃盗の着手を認めた判例がある（C_S40_0309）。"},
    {"id": "taking_completed", "kind": "question", "label": "占有が移転したか（既遂）",
     "question": "占有者の意思に反して、その物の占有が行為者又は第三者に移転した",
     "criteria": {"true": "占有が移転した（既遂）", "false": "占有の移転に至らなかった（未遂）"},
     "yes": "knowledge", "no": "knowledge", "if_contested": "yes",
     "flags": {"no": "未遂（243条・43条）"},
     "statutes": ["刑法235条", "刑法243条", "刑法43条"], "sources": ["S_EGOV"],
     "note": "移転に至らなければ窃盗未遂（243条）。中止犯（43条ただし書）は本フローでは扱わない。"},
    {"id": "knowledge", "kind": "question", "label": "故意（事実の認識）",
     "question": "行為者は行為の時点で、その物が他人の財物であり（242条の場合を含む）、自らの行為によってその占有が自己又は第三者に移ることを認識していた",
     "criteria": {"true": "認識していた", "false": "自分の物と誤信していたなど、認識を欠いていた"},
     "yes": "exclusion_intent", "no": "T_NO_KNOWLEDGE", "if_contested": "yes",
     "statutes": ["刑法38条1項"], "sources": ["S_EGOV"],
     "note": "罪を犯す意思がない行為は罰しない（38条1項）。窃盗に過失犯の処罰規定はない。"},
    {"id": "exclusion_intent", "kind": "question", "label": "権利者排除意思",
     "question": "行為者には、権利者を排除して、他人の物を自己の所有物のように扱う意思があった。返還するつもりの一時使用であっても、相当の時間にわたり完全に自己の支配下に置く意図があれば肯定されうる",
     "criteria": {"true": "権利者排除意思がある", "false": "ごく短時間の無断使用にとどまるなど、権利者排除意思がない"},
     "yes": "utilization_intent", "no": "T_USE_ONLY", "if_contested": "yes",
     "statutes": ["刑法235条"], "sources": ["C_T04_0521", "C_S26_0713", "C_S55_1030"],
     "note": "不法領得の意思は条文にない判例上の要件（C_T04_0521、C_S26_0713）。元の場所に戻すつもりで他人の自動車を数時間乗り回した事案で不正領得の意思を認めた判例がある（C_S55_1030）。"},
    {"id": "utilization_intent", "kind": "question", "label": "利用処分意思",
     "question": "行為者には、その物の経済的用法に従って利用し又は処分する意思（その物から何らかの効用を得る意思）があった。単に捨てる・壊す・隠すだけの意思しかない場合はこれにあたらない",
     "criteria": {"true": "利用処分意思がある", "false": "廃棄・毀棄・隠匿の意思しかない"},
     "yes": "justification", "no": "X_261", "if_contested": "yes",
     "statutes": ["刑法235条", "刑法259条", "刑法261条"], "sources": ["C_T04_0521", "C_H16_1130"],
     "note": "他人宛ての送達書類を廃棄するだけの目的で受領した事案で、詐欺罪の不法領得の意思を否定した判例がある（C_H16_1130。詐欺罪の事案）。否定されれば毀棄・隠匿の罪の問題となる。"},
    {"id": "justification", "kind": "question", "label": "違法性阻却事由",
     "question": "行為は、法令又は正当な業務による行為（35条）、正当防衛（36条）、緊急避難（37条）その他の事由によって違法性が阻却される。自己の権利を実行する目的であることだけでは直ちに阻却されない",
     "criteria": {"true": "違法性が阻却される", "false": "違法性は阻却されない"},
     "yes": "T_JUSTIFIED", "no": "under14", "if_contested": "no",
     "statutes": ["刑法35条", "刑法36条", "刑法37条"], "sources": ["S_EGOV", "C_H01_0707"],
     "note": "C_H01_0707 は、自動車の引揚げが社会通念上借主に受忍を求める限度を超えた違法なものであるとした。"},
    {"id": "under14", "kind": "question", "label": "14歳未満か（41条）",
     "question": "行為者は行為の時点で14歳に満たなかった",
     "criteria": {"true": "14歳未満であった", "false": "14歳以上であった"},
     "yes": "T_UNDER14", "no": "insanity", "if_contested": "no",
     "statutes": ["刑法41条"], "sources": ["S_EGOV"],
     "note": "十四歳に満たない者の行為は罰しない（41条）。"},
    {"id": "insanity", "kind": "question", "label": "心神喪失か（39条1項）",
     "question": "行為者は行為の時点で心神喪失の状態にあった",
     "criteria": {"true": "心神喪失の状態にあった", "false": "心神喪失の状態ではなかった"},
     "yes": "T_INSANE", "no": "diminished", "if_contested": "no",
     "statutes": ["刑法39条1項"], "sources": ["S_EGOV"],
     "note": "心神喪失者の行為は罰しない（39条1項）。"},
    {"id": "diminished", "kind": "question", "label": "心神耗弱か（39条2項）",
     "question": "行為者は行為の時点で心神耗弱の状態にあった",
     "criteria": {"true": "心神耗弱の状態にあった", "false": "心神耗弱の状態ではなかった"},
     "yes": "relative_close", "no": "relative_close", "if_contested": "no",
     "flags": {"yes": "心神耗弱（39条2項・必要的減軽）"},
     "statutes": ["刑法39条2項"], "sources": ["S_EGOV"],
     "note": "心神耗弱者の行為はその刑を減軽する（39条2項）。"},
    {"id": "relative_close", "kind": "question", "label": "配偶者・直系血族・同居の親族か（244条1項）",
     "question": "行為者と、その物の所有者及び占有者の双方との間に、配偶者、直系血族又は同居の親族のいずれかの関係がある",
     "criteria": {"true": "所有者・占有者の双方とその関係がある", "false": "一方又は双方とその関係がない"},
     "yes": "T_EXEMPT", "no": "relative_other", "if_contested": "no",
     "statutes": ["刑法244条1項", "刑法244条3項"], "sources": ["S_EGOV", "C_H06_0719", "C_H20_0218"],
     "note": "所有者以外の者が占有する財物について、親族関係は所有者と占有者の双方との間に必要とした判例がある（C_H06_0719）。家庭裁判所が選任した未成年後見人の横領には244条1項は準用されないとした判例もある（C_H20_0218、横領罪の事案）。"},
    {"id": "relative_other", "kind": "question", "label": "その他の親族か（244条2項）",
     "question": "行為者と、その物の所有者及び占有者の双方との間に、配偶者・直系血族・同居の親族以外の親族関係がある",
     "criteria": {"true": "双方とその他の親族関係がある", "false": "双方とその他の親族関係があるとはいえない（双方と親族関係はあるが種類が異なる場合を含む）"},
     "yes": "T_COMPLAINT", "no": "relative_mixed", "if_contested": "no",
     "statutes": ["刑法244条2項", "刑法244条3項"], "sources": ["S_EGOV", "C_H06_0719"],
     "note": "告訴がなければ公訴を提起できない（244条2項）。"},
    {"id": "relative_mixed", "kind": "question", "label": "親族関係の種類が混在するか（244条）",
     "question": "行為者は、その物の所有者及び占有者の双方と親族関係にあるが、一方とは配偶者・直系血族・同居の親族のいずれかの関係、他方とはそれ以外の親族関係である",
     "criteria": {"true": "双方と親族関係があり、その種類が異なる", "false": "一方又は双方と親族関係がない"},
     "yes": "T_KIN_MIXED", "no": "T_THEFT", "if_contested": "yes",
     "statutes": ["刑法244条1項", "刑法244条2項"], "sources": ["S_EGOV", "C_H06_0719"],
     "note": "C_H06_0719 は、244条1項の適用には所有者と占有者の双方との間に親族関係を要するとした。双方との関係の種類が異なる場合の扱いを示した判例は、本リポジトリの調査では確認できていない。"},

    {"id": "T_THEFT", "kind": "terminal", "category": "path_end", "label": "窃盗罪（235条）検討経路の終点",
     "text": "235条の各要素を肯定する経路の終点。法定刑は十年以下の拘禁刑又は五十万円以下の罰金。本ツールは成否を判定しない。争いありの点と代替経路を確認すること。",
     "statutes": ["刑法235条"], "sources": ["S_EGOV", "S_MOJ_KOKINKEI"]},
    {"id": "T_NOT_ZAIBUTSU", "kind": "terminal", "category": "not_established", "label": "財物にあたらない",
     "text": "財物（有体物・電気）にあたらない経路。財産上の利益の取得は235条の対象外。236条2項・246条2項など利益を対象とする罪は別途検討。",
     "statutes": ["刑法235条", "刑法236条2項", "刑法246条2項"], "sources": ["S_EGOV"]},
    {"id": "X_235_2", "kind": "terminal", "category": "exit", "label": "不動産侵奪罪（235条の2）へ",
     "text": "不動産を対象とする経路。不動産侵奪罪（235条の2）を検討する。",
     "statutes": ["刑法235条の2"], "sources": ["S_EGOV"]},
    {"id": "T_OWN_PROPERTY", "kind": "terminal", "category": "not_established", "label": "他人の財物にあたらない",
     "text": "自己の物（又は無主物）で、242条の場合にもあたらない経路。",
     "statutes": ["刑法235条", "刑法242条"], "sources": ["S_EGOV"]},
    {"id": "X_252", "kind": "terminal", "category": "exit", "label": "横領罪（252条・253条）へ",
     "text": "自己の占有する他人の物を領得する経路。横領罪（252条、業務上は253条）を検討する。",
     "statutes": ["刑法252条", "刑法253条"], "sources": ["S_EGOV"]},
    {"id": "X_254", "kind": "terminal", "category": "exit", "label": "遺失物等横領罪（254条）へ",
     "text": "占有を離れた他人の物を領得する経路。遺失物等横領罪（254条）を検討する。",
     "statutes": ["刑法254条"], "sources": ["S_EGOV", "C_H16_0825"]},
    {"id": "X_236", "kind": "terminal", "category": "exit", "label": "強盗罪（236条）へ",
     "text": "暴行・脅迫を手段とする経路。強盗罪（236条）を検討する。",
     "statutes": ["刑法236条", "刑法238条"], "sources": ["S_EGOV"]},
    {"id": "X_246", "kind": "terminal", "category": "exit", "label": "詐欺罪（246条）へ",
     "text": "欺かれた相手方の交付による経路。詐欺罪（246条）を検討する。",
     "statutes": ["刑法246条"], "sources": ["S_EGOV"]},
    {"id": "T_NOT_STARTED", "kind": "terminal", "category": "not_established", "label": "実行の着手なし",
     "text": "実行の着手に至らない経路。窃盗の予備を処罰する規定はない。",
     "statutes": ["刑法43条", "刑法243条"], "sources": ["S_EGOV", "C_S40_0309"]},
    {"id": "T_NO_KNOWLEDGE", "kind": "terminal", "category": "not_established", "label": "故意なし（38条1項）",
     "text": "事実の認識を欠く経路。罪を犯す意思がない行為は罰しない（38条1項）。",
     "statutes": ["刑法38条1項"], "sources": ["S_EGOV"]},
    {"id": "T_USE_ONLY", "kind": "terminal", "category": "not_established", "label": "権利者排除意思なし（使用窃盗）",
     "text": "権利者排除意思を否定する経路（いわゆる使用窃盗）。ただし返還意思のある一時使用でも肯定した判例がある（C_S55_1030）。",
     "statutes": ["刑法235条"], "sources": ["C_T04_0521", "C_S55_1030"]},
    {"id": "X_261", "kind": "terminal", "category": "exit", "label": "毀棄・隠匿の罪（259条・261条など）へ",
     "text": "利用処分意思を否定する経路。器物損壊等（261条）、私用文書等毀棄（259条）などを検討する。",
     "statutes": ["刑法259条", "刑法261条"], "sources": ["S_EGOV", "C_H16_1130"]},
    {"id": "T_JUSTIFIED", "kind": "terminal", "category": "not_established", "label": "違法性阻却",
     "text": "違法性阻却事由を肯定する経路（35条〜37条など）。",
     "statutes": ["刑法35条", "刑法36条", "刑法37条"], "sources": ["S_EGOV"]},
    {"id": "T_UNDER14", "kind": "terminal", "category": "not_established", "label": "14歳未満（41条）",
     "text": "十四歳に満たない者の行為は罰しない（41条）。",
     "statutes": ["刑法41条"], "sources": ["S_EGOV"]},
    {"id": "T_INSANE", "kind": "terminal", "category": "not_established", "label": "心神喪失（39条1項）",
     "text": "心神喪失者の行為は罰しない（39条1項）。",
     "statutes": ["刑法39条1項"], "sources": ["S_EGOV"]},
    {"id": "T_EXEMPT", "kind": "terminal", "category": "special", "label": "刑の免除（244条1項）",
     "text": "配偶者・直系血族・同居の親族との間の窃盗（未遂を含む）は刑を免除する（244条1項）。親族でない共犯には適用しない（244条3項）。",
     "statutes": ["刑法244条1項", "刑法244条3項"], "sources": ["S_EGOV", "C_H06_0719"]},
    {"id": "T_COMPLAINT", "kind": "terminal", "category": "special", "label": "親告罪（244条2項）",
     "text": "その他の親族との間の窃盗は、告訴がなければ公訴を提起できない（244条2項）。親族でない共犯には適用しない（244条3項）。",
     "statutes": ["刑法244条2項", "刑法244条3項"], "sources": ["S_EGOV", "C_H06_0719"]},
    {"id": "T_KIN_MIXED", "kind": "terminal", "category": "special", "label": "親族関係の種類が混在（244条・未解決）",
     "text": "所有者・占有者の双方と親族関係があるが、その種類が異なる経路。244条1項（刑の免除）と2項（親告罪）のどちらがどの範囲で適用されるかは、本リポジトリが確認できた資料からは定まらないため、結論を示さない。親族でない共犯には適用しない（244条3項）。",
     "statutes": ["刑法244条1項", "刑法244条2項", "刑法244条3項"], "sources": ["S_EGOV", "C_H06_0719"]}
  ],
  "sources": {
    "S_EGOV": {"court": null, "date": "2026-11-27 取得", "type": "法令", "case_no": null,
      "reporter": "刑法（明治四十年法律第四十五号）e-Gov法令検索", "status": "statute",
      "url": "https://laws.e-gov.go.jp/law/140AC0000000045",
      "summary": "条文はe-Gov法令API（https://laws.e-gov.go.jp/api/1/lawdata/140AC0000000045）で確認した現行条文。"},
    "S_MOJ_KOKINKEI": {"court": null, "date": "2025-06-01 施行", "type": "法務省の案内", "case_no": null,
      "reporter": "刑法等の一部を改正する法律（令和4年法律第67号）", "status": "statute",
      "url": "https://www.moj.go.jp/KANBOU/KOHOSHI/no89/3.html",
      "summary": "懲役・禁錮に代わり拘禁刑が創設され、令和7年6月1日に導入された。"},
    "C_H16_0825": {"court": "最高裁判所第三小法廷", "date": "平成16年8月25日", "type": "決定",
      "case_no": "平成16(あ)882", "reporter": "刑集58巻6号515頁", "status": "primary",
      "url": "https://www.courts.go.jp/hanrei/50088/detail2/index.html",
      "summary": "公園のベンチに置き忘れたポシェットを、被害者が約27m離れた時点で領得した行為は窃盗罪にあたる。"},
    "C_H01_0707": {"court": "最高裁判所第三小法廷", "date": "平成元年7月7日", "type": "決定",
      "case_no": "昭和59(あ)1168", "reporter": "刑集43巻7号607頁", "status": "primary",
      "url": "https://www.courts.go.jp/hanrei/50313/detail2/index.html",
      "summary": "自動車金融で所有権を取得した貸主が、借主の事実上の支配内にある自動車を無断で引き揚げた行為に窃盗罪が成立する。"},
    "C_S26_0713": {"court": "最高裁判所第二小法廷", "date": "昭和26年7月13日", "type": "判決",
      "case_no": "昭和26(れ)347", "reporter": "刑集5巻8号1437頁", "status": "primary",
      "url": "https://www.courts.go.jp/hanrei/56799/detail2/index.html",
      "summary": "不正領得の意思は永続的に経済的利益を保持する意思を要せず、乗り捨てる意思で他人の船を奪った場合にも認められる。"},
    "C_S55_1030": {"court": "最高裁判所第二小法廷", "date": "昭和55年10月30日", "type": "決定",
      "case_no": "昭和55(あ)1081", "reporter": "刑集34巻5号357頁", "status": "primary",
      "url": "https://www.courts.go.jp/hanrei/50215/detail2/index.html",
      "summary": "元の場所に戻すつもりで他人の自動車を無断で数時間乗り回した事案で、不正領得の意思を認めた。"},
    "C_H16_1130": {"court": "最高裁判所第二小法廷", "date": "平成16年11月30日", "type": "決定",
      "case_no": "平成16(あ)761", "reporter": "刑集58巻8号1005頁", "status": "primary",
      "url": "https://www.courts.go.jp/hanrei/50087/detail2/index.html",
      "summary": "他人宛ての送達書類を廃棄するだけの意図で他人を装って受領した行為について、詐欺罪の不法領得の意思を否定した。"},
    "C_S40_0309": {"court": "最高裁判所第二小法廷", "date": "昭和40年3月9日", "type": "決定",
      "case_no": "昭和39(あ)2131", "reporter": "刑集19巻2号69頁", "status": "primary",
      "url": "https://www.courts.go.jp/hanrei/51760/detail2/index.html",
      "summary": "電気器具店内で煙草売場の方へ行きかけた時点で窃盗の着手を認めた事例。"},
    "C_H20_0218": {"court": "最高裁判所第一小法廷", "date": "平成20年2月18日", "type": "決定",
      "case_no": "平成19(あ)1230", "reporter": "刑集62巻2号37頁", "status": "primary",
      "url": "https://www.courts.go.jp/hanrei/35770/detail2/index.html",
      "summary": "家庭裁判所が選任した未成年後見人が被後見人の財物を横領した場合、244条1項は準用されない。"},
    "C_T04_0521": {"court": "大審院", "date": "大正4年5月21日", "type": "判決",
      "case_no": null, "reporter": "刑録21輯663頁（二次資料の記載。原典未照合）", "status": "secondary",
      "url": "https://hdl.handle.net/2115/91417",
      "summary": "不法領得の意思を「権利者を排除して他人の物を自己の所有物と同様にその経済的用法に従って利用し又は処分する意思」とする定義の出典として引用される判例（北大法学論集74巻4・5・6号の判例研究による。原典未照合）。"},
    "C_H06_0719": {"court": "最高裁判所第二小法廷", "date": "平成6年7月19日", "type": "決定",
      "case_no": null, "reporter": null, "status": "secondary",
      "url": "https://law-lib.jp/subjects/3/precedents/1290",
      "summary": "所有者以外の者が占有する財物の窃盗で244条1項が適用されるには、親族関係が所有者と占有者の双方との間に必要（掲載判例集は未検証）。"}
  }
}
```

## 5. theft_flow.py (stdlib only, target under 250 lines; round 2: under 360 lines)

Round 2: `run`, `jev_ask` and `main` are amended, and `validate_case` and `report` are added, by §12.3–§12.7.

Allowed imports only: `argparse, json, os, re, subprocess, sys`. Use `typing` is not needed; no f-string `=`
specifiers or `match` (Python 3.9). Module-level constants:

```
HERE = os.path.dirname(os.path.abspath(__file__))
FLOWCHART = os.path.join(HERE, "flowchart.json")
README = os.path.join(HERE, "README.md")
JEV_CMD = ["jev", "ask"]
JEV_TIMEOUT = 120
```

Functions (exact names and signatures; tests import them):

1. `load(path=FLOWCHART) -> dict` — `json.load` with `encoding="utf-8"`.
2. `validate(fc) -> list` — returns a list of error strings (empty = valid). Checks:
   - every node id unique; `start` exists and is a question;
   - each question has all keys from §3, `if_contested` in `("yes","no")`, `yes`/`no` targets exist,
     `flags` keys (if present) ⊆ `{"yes","no"}`;
   - each terminal has `category` in the four values;
   - every id in any `sources` list exists in `fc["sources"]`;
   - each source has non-empty `url` starting with `https://` and `status` in `primary|secondary|statute`;
   - `"{facts}"` occurs exactly once in `state_template`;
   - `0 < no_max < yes_min < 1`;
   - graph has no cycle (DFS from `start`) and every node is reachable from `start`.
3. `decide(p, thresholds) -> str` — `"yes"` if `p >= yes_min`, `"no"` if `p <= no_max`, else `"contested"`.
4. `run(fc, facts, ask) -> dict` — walk from `start`. `ask(state, node)` returns a float. `state =
   fc["state_template"].format(facts=facts)`. For each question: `p = ask(state, node)`; `d = decide(...)`;
   `taken = d if d != "contested" else node["if_contested"]`; if contested append
   `{"node": id, "p": p, "assumed": taken, "alternative": node[other branch]}` to `contested`; if
   `node.get("flags", {}).get(taken)` append it to `flags`; append `{"node", "p", "decision": d, "taken": taken}`
   to `path`. Stop at the terminal. Return
   `{"path": [...], "terminal": id, "terminal_label": label, "terminal_text": text, "conditional": bool(contested),
   "contested": [...], "flags": [...], "citations": {node_id: node["sources"] for each visited node incl. terminal}}`.
5. `stub_ask(answers) -> callable` — returns `ask(state, node)` that returns `float(answers[node["id"]])`;
   a missing id raises `KeyError`.
6. `jev_ask(state, node) -> float` — request
   `{"state": state, "questions": [{"id": node["id"], "type": "noul", "instructions": node["question"],
   "criteria": node["criteria"]}]}`, sent with
   `subprocess.run(JEV_CMD, input=json.dumps(req, ensure_ascii=False), capture_output=True, text=True,
   timeout=JEV_TIMEOUT)`. If returncode != 0 or the output has `"error"`, raise `RuntimeError("jev: " + text)`
   where text is the stdout `error` code (never include stdin, env or keys). Return
   `float(out["answers"][node["id"]]["noul"])`; raise `RuntimeError` if not 0 ≤ p ≤ 1. Never read the key,
   env vars, or config files.
7. `mermaid(fc) -> str` — lines, `\n` joined, no trailing newline:
   - `flowchart TD`
   - for each node in order: question → `  {id}{{"{label}"}}` (i.e. `  zaibutsu{"財物か（有体物・電気）"}`),
     then `  {id} -->|はい| {yes}` and `  {id} -->|いいえ| {no}`; terminal → `  {id}(["{label}"])`.
   - escape `"` in labels as `#quot;`.
8. `sources_table(fc) -> str` — Markdown table, header
   `| ID | 裁判所・日付・種別 | 事件番号 | 掲載 | 検証 | URL |` then `|---|---|---|---|---|---|`, one row per
   source in dict order; `null` → `—`; court/date/type joined with a space, skipping nulls;
   status shown as `primary`→`原典確認`, `secondary`→`二次資料のみ`, `statute`→`法令`.
9. `render_readme(text, fc) -> str` — replace everything between
   `<!-- BEGIN GENERATED: mermaid -->` and `<!-- END GENERATED: mermaid -->` with
   `"\n```mermaid\n" + mermaid(fc) + "\n```\n"`, and between `<!-- BEGIN GENERATED: sources -->` and
   `<!-- END GENERATED: sources -->` with `"\n" + sources_table(fc) + "\n"`. Markers are kept. Missing marker →
   `ValueError`.
10. `compare(result, expected) -> list` — mismatch strings for: `[s["node"] for s in path]` vs
    `expected["path"]`; terminal; `sorted(c["node"] for c in contested)` vs `sorted(expected["contested"])`;
    flags list vs `expected["flags"]`.
11. `main(argv=None) -> int`, argparse subcommands:
    - `validate` → print errors to stderr, return 1 if any else print `OK` and return 0.
    - `mermaid` → print `mermaid(fc)`, return 0.
    - `readme [--check]` → render; with `--check` return 1 (stderr `README out of date`) if different, else 0;
      without, write file (utf-8) and return 0.
    - `run CASE (--stub | --live)` (mutually exclusive, required). Load case JSON; validate flowchart first
      (exit 1 if invalid). `--live`: first print to stderr
      `注意: 事実テキストは Jev の外部APIへ送信されます。架空の事実だけを使ってください。`.
      Print result as `json.dumps(result, ensure_ascii=False, indent=2)` to stdout, including `"case": case["id"]`
      and `"mode"`. Then `compare`: `--stub` returns 1 on mismatch (mismatches to stderr), else 0; `--live`
      prints mismatches to stderr prefixed `参考（不一致）: ` and returns 0. Missing stub answer → stderr
      `stub answer missing: <id>` and return 2. `RuntimeError` from Jev → stderr message, return 3.
    - `if __name__ == "__main__": sys.exit(main())`.

## 6. Case files (copy verbatim; all facts fictional, actors only "X" and "Y", plus "Xの母" in c09)

Common order of the full path (abbrev. FULL):
`["zaibutsu","not_realty","owned_by_other","possessed_by_other","robbery_means","fraud_means","taking_started","taking_completed","knowledge","exclusion_intent","utilization_intent","justification","under14","insanity","diminished","relative_close","relative_other","relative_mixed"]`
(round 2 appended `relative_mixed`).
In each file write the path list out in full (do not use a variable). Base stub answers (BASE; round 2 appended
`relative_mixed`):
`{"zaibutsu":0.99,"not_realty":0.99,"owned_by_other":0.98,"possessed_by_other":0.97,"robbery_means":0.02,"fraud_means":0.03,"taking_started":0.97,"taking_completed":0.95,"knowledge":0.95,"exclusion_intent":0.93,"utilization_intent":0.92,"justification":0.03,"under14":0.02,"insanity":0.03,"diminished":0.05,"relative_close":0.02,"relative_other":0.02,"relative_mixed":0.02}`.
Each file contains BASE written out in full with the overrides listed. Schema:
`{"id", "title", "facts", "stub_answers": {...}, "expected": {"path": [...], "terminal", "contested": [...], "flags": [...]}}`.

| file | id | title | facts | overrides | expected path | terminal | contested | flags |
|---|---|---|---|---|---|---|---|---|
| c01_shoplifting.json | c01 | 万引き（典型例） | Xはスーパーマーケットで陳列棚の菓子をかばんに入れ、代金を支払わずに店外へ出て帰宅した。XとYは親族ではなく、Xは30歳で精神の障害はない。 | none | FULL | T_THEFT | [] | [] |
| c02_bench.json | c02 | ベンチの置き忘れ（占有が争点） | Yは公園のベンチにかばんを置いたまま立ち去り、約30m離れた。その時点でXはかばんを持ち去り、自宅で中の現金を使った。XとYは親族ではなく、Xは30歳で精神の障害はない。 | possessed_by_other 0.55 | FULL | T_THEFT | ["possessed_by_other"] | [] |
| c03_lost_wallet.json | c03 | 路上の落とし物 | Xは歩道に落ちていた財布を拾い、中の現金を自分のものにした。財布は前日から同じ場所に落ちていたことがXにも分かっており、落とし主は近くにいなかった。 | possessed_by_other 0.08, actor_possessed 0.03 | ["zaibutsu","not_realty","owned_by_other","possessed_by_other","actor_possessed"] | X_254 | [] | [] |
| c04_bicycle_joyride.json | c04 | 自転車の一時使用（排除意思が争点） | Xは駅の駐輪場にあったYの自転車を無断で乗り出し、約30分後に元の場所へ戻すつもりで、実際に30分後に戻した。XとYは親族ではなく、Xは30歳で精神の障害はない。 | exclusion_intent 0.45 | FULL | T_THEFT | ["exclusion_intent"] | [] |
| c05_sibling.json | c05 | 同居の兄の財布 | Xは同居している兄Yの財布から、Yの現金1万円を無断で抜き取り、自分の買い物に使った。財布はYが所有し、Yが自室で保管していた。Xは30歳で精神の障害はない。 | relative_close 0.96 | ["zaibutsu","not_realty","owned_by_other","possessed_by_other","robbery_means","fraud_means","taking_started","taking_completed","knowledge","exclusion_intent","utilization_intent","justification","under14","insanity","diminished","relative_close"] | T_EXEMPT | [] | [] |
| c06_deception.json | c06 | 店員を欺いて受け取る | Xは店のレジで、店員Yに「代金はもう支払った」と嘘を言った。Yはこれを信じ、カウンターの商品をXに手渡し、Xはそれを持ち帰った。 | fraud_means 0.90 | ["zaibutsu","not_realty","owned_by_other","possessed_by_other","robbery_means","fraud_means"] | X_246 | [] | [] |
| c07_attempt.json | c07 | 隠す直前に声をかけられた | Xは家電量販店で売り物のイヤホンを手に取り、上着の内側に入れて持ち去ろうとしたが、入れる直前に店員に声をかけられ、商品を棚に戻した。XとYは親族ではなく、Xは30歳で精神の障害はない。 | taking_started 0.85, taking_completed 0.10 | FULL | T_THEFT | [] | ["未遂（243条・43条）"] |
| c08_under14.json | c08 | 13歳の行為 | 13歳のXは文房具店で消しゴムをポケットに入れ、代金を支払わずに店外へ出た。 | under14 0.97 | ["zaibutsu","not_realty","owned_by_other","possessed_by_other","robbery_means","fraud_means","taking_started","taking_completed","knowledge","exclusion_intent","utilization_intent","justification","under14"] | T_UNDER14 | [] | [] |
| c09_mixed_kin.json | c09 | 親族関係の種類が混在（叔父の物を同居の母が保管） | Xは、別居している叔父Yが所有し、Xと同居しているXの母が預かって自宅で保管していた現金1万円を、無断で持ち出して自分の買い物に使った。Xは30歳で精神の障害はない。 | relative_close 0.05, relative_other 0.05, relative_mixed 0.95 | FULL | T_KIN_MIXED | [] | [] |

Stub answers for nodes not on a case's path may stay in the file (BASE has all question nodes except
`own_but_possessed` and `actor_possessed`; add `actor_possessed` only in c03). Expected outputs are what the
stub yields under §4; the live run is informational only.

## 7. tests/test_theft_flow.py (unittest, offline)

Round 2: imports, tests 3, 6 and 11 are amended and tests 14–17 are added by §12.8.

Imports allowed: `ast, json, os, re, subprocess, sys, unittest, unittest.mock`. Insert the repo root into
`sys.path` and `import theft_flow as tf`. Tests (names exact):

1. `test_flowchart_valid` — `tf.validate(tf.load()) == []`.
2. `test_decide_boundaries` — 0.75→yes, 0.25→no, 0.7499→contested, 0.2501→contested, 0.5→contested.
3. `test_contested_records_alternative` — run c02 with stub; `contested == [{"node": "possessed_by_other",
   "p": 0.55, "assumed": "yes", "alternative": "actor_possessed"}]` and `conditional is True`.
4. `test_all_cases_match_expected` — for every `cases/*.json`: `tf.compare(tf.run(fc, c["facts"],
   tf.stub_ask(c["stub_answers"])), c["expected"]) == []` (use `subTest`).
5. `test_stub_never_calls_jev` — patch `subprocess.run` with `side_effect=AssertionError`; run c01 stub.
6. `test_jev_ask_request_and_parse` — patch `subprocess.run` to return an object with `returncode=0`,
   `stdout='{"answers":{"zaibutsu":{"type":"noul","noul":0.8}}}'`; assert return 0.8; assert the `input`
   kwarg parses to a request whose single question has `id=="zaibutsu"`, `type=="noul"`,
   `instructions == node["question"]`, and first positional arg `== ["jev","ask"]`.
7. `test_jev_ask_error` — returncode 2, stdout `'{"error":"auth_failed"}'` → `RuntimeError`.
8. `test_validate_rejects_bad` — copy of fc (via json round trip) with (a) a dangling `yes`, (b) a cycle
   (`relative_other.no = "zaibutsu"`), (c) an unknown source id: each gives a non-empty error list.
9. `test_mermaid` — output starts with `flowchart TD`, contains every node id, contains `-->|はい|` and
   `-->|いいえ|`, and a label containing `"` is escaped as `#quot;` (test with a modified copy).
10. `test_readme_in_sync` — `tf.render_readme(readme_text, fc) == readme_text`.
11. `test_stdlib_imports_only` — parse `theft_flow.py` and the test file with `ast`; every top-level module of
    every `Import`/`ImportFrom` is in the allowed set `{"argparse","ast","json","os","re","subprocess","sys",
    "unittest","theft_flow"}`.
12. `test_no_personal_data_or_secrets` — walk the repo (skip `.git`, `__pycache__`); for every text file
    assert no match of `r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"` and no match (case-insensitive) of
    `r"api[_-]?key\s*[:=]|sk-[A-Za-z0-9]{16}|" + "/" + "Users" + "/"` (build the path part by concatenation so the
    test file does not match itself). Skip `PLAN.md` for the email pattern only (it quotes the commit trailer).
13. `test_sources_shape` — every source has an `https://` url; every `secondary` source with a `reporter`
    that is not null contains `未照合` or is null.

## 8. README.md (Japanese; write this structure, prose may be written freely within each heading)

Round 2: §12.9 gives exact replacement text for 仕組み, 先行研究, 限界 and 検証方法, and a new section 実行例の観察.

1. `# 窃盗罪フローチャート（Jev 駆動・思考実験）`
2. `## これは何か` — 刑法235条の検討順をフローチャートにし、各分岐の「事実がその要件にあたるか」を Jev に
   確率で尋ねる思考実験。判断が割れる分岐を「争いあり」として、条文・判例と代替経路つきで示す。結論（有罪・
   無罪）は出さない。
3. `## 法的助言ではありません` — 実在の事件・相談に使わない。法令は 2026-11-27 時点（拘禁刑は 2025-06-01
   から）。判例は要旨の要約であり網羅的でない。
4. `## プライバシーの注意` — `run --live` は事実テキストを Jev の外部 API に送信する。架空の事実だけを入力する。
   実名・住所・連絡先・実際の出来事を書かない。
5. `## 仕組み` — flowchart.json が唯一の情報源。閾値 0.75 / 0.25、その間は争いあり、争いありの場合は
   `if_contested` の分岐を仮定して進み、反対の分岐先を代替経路として記録する。
6. `## フローチャート` + the mermaid markers:
   `<!-- BEGIN GENERATED: mermaid -->` / `<!-- END GENERATED: mermaid -->`.
7. `## 出典` — one sentence: 条文は e-Gov、判例は裁判所ウェブサイトの裁判例検索で確認したもの（原典確認）と、
   二次資料でしか確認できなかったもの（二次資料のみ）を区別。最判昭和32年11月8日など確認できなかった判例は
   載せていない。Then the sources markers `<!-- BEGIN GENERATED: sources -->` / `<!-- END GENERATED: sources -->`.
7b. `## 先行研究` — 本リポジトリは手法の新規性を主張しない旨を述べ、法律論理流れ図（吉野一らの研究、1980年代）、
   PROLEG（刑法への適用を含む）、Herrmann & Breitinger (2026)、von Cossel の Rulemapping (2026) が近い先行例
   であることを一文ずつ紹介し、`[REFERENCES.md](REFERENCES.md)` へリンクする。REFERENCES.md にない事実や文献を
   足さない。
8. `## 限界` — bullet list: 中止犯（43条ただし書）・共犯・罪数・期待可能性・違法性の意識・242条の解釈の学説対立
   （本権説と占有説）・量刑は扱わない; 各ノードの確率は Jev の推定で、判例の結論ではない; 争いありの閾値は
   恣意的; 一つの分岐ずつ独立に尋ねるので、分岐間の整合は保証しない。
9. `## 検証方法` — the commands of §10 in code blocks, one command per block.
10. `## ライセンス（未定）` — 候補として、コードは MIT または Apache-2.0、文章（README・ノード文）は
    CC BY 4.0 を挙げる。決定はリポジトリの所有者が行う（現時点では LICENSE ファイルなし）。

After writing README with empty marker blocks, run `python3 theft_flow.py readme` to fill them.
No personal names, emails, usernames or absolute paths in README.

## 9. Git (local only)

```
cd ~/Developer/theft-flowchart
git init
git config user.name "theft-flowchart"
git config user.email "theft-flowchart@localhost"
```
(the email is in `.git/config` only, which the content check skips). After all checks in §10 pass:
`git add -A && git commit` with message
`Initial thought-experiment flowchart for Penal Code art. 235` followed by a blank line and
`Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>`. Never `git remote add`, never push.
(ACT round 2: the first commit carries a `Claude Haiku 5.5` trailer because the Do lane, Haiku, made it. Accepted
as correct; it is not amended. The round-2 commit is specified in §12.10.)

## 10. Acceptance criteria (all run from the repo root, each must exit 0)

1. `python3 -m py_compile theft_flow.py tests/test_theft_flow.py`
2. `python3 -c "import json;json.load(open('flowchart.json',encoding='utf-8'))"`
3. `python3 theft_flow.py validate` (prints `OK`)
4. `python3 -m unittest discover -s tests -v` (17 tests after round 2, all pass, no network)
5. `for f in cases/*.json; do python3 theft_flow.py run --stub "$f" > /dev/null || exit 1; done`
6. `python3 theft_flow.py readme --check`
7. `test "$(ls cases | wc -l | tr -d ' ')" = 9` (round 2 added c09)
8. `test -z "$(git remote)"`
9. `! grep -rInE '[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}' --exclude-dir=.git --exclude=PLAN.md .`
10. `! grep -rIniE 'typesaf[e]|/User[s]/' --exclude-dir=.git .` (no key names, no absolute home paths; the
    Check stage additionally greps for the owner's login and real name, which are deliberately not written here)
11. `git status --porcelain` is empty after the commit, and `git log --oneline | wc -l` is 2 after round 2
    (the round-1 commit plus the round-2 commit; no amend, no squash).
12. The Check stage parses the §4 JSON block out of PLAN.md and asserts it equals `flowchart.json`
    (`json.loads` both, compare with `==`).
13. (round 2) `python3 theft_flow.py run --stub --json cases/c01_shoplifting.json | python3 -c "import json,sys;json.load(sys.stdin)"`
14. (round 2) `python3 theft_flow.py run --stub cases/c02_bench.json | grep -q 'https://www.courts.go.jp/hanrei/50088/detail2/index.html'`
15. (round 2) `python3 theft_flow.py run --stub cases/c09_mixed_kin.json | grep -q '親族関係の種類が混在'`
16. (round 2) `! grep -rIn 'law-lib.jp/subjects/3/precedents/1288' --exclude-dir=.git --exclude=PLAN.md .`

Optional live run (not part of acceptance; sends fictional facts to the external API; the orchestrator or user
runs it, not the Do lane): `python3 theft_flow.py run --live cases/c02_bench.json`. Expected: exit 0; a
contested list that may differ from the stub; mismatches are printed as 参考（不一致）.

## 11. Out of scope / stop conditions for the implementer

- Do not add nodes, cases, citations, dependencies, CI, a LICENSE, or a remote (beyond exactly what §12 adds).
- Do not call `jev` (live) during implementation or tests.
- Do not read or print any key or Jev config.
- If any acceptance command fails twice for the same reason, stop and report the command and last output lines.

## 12. Round 2 fixes

ACT decisions, 2026-11-27. Implementer: Do lane (Haiku). Every string, code fragment and test below is final;
copy verbatim. Work from the repo root. Touch only: `flowchart.json`, `theft_flow.py`, `tests/test_theft_flow.py`,
`README.md`, `cases/*.json` (all nine). Do not edit `PLAN.md` or `REFERENCES.md`. Do not call `jev`.

### 12.0 Decisions (for the record; nothing to implement here)

| # | finding | decision |
|---|---|---|
| 1 | shared-target nodes lose 未遂/心神耗弱 when contested | fix: contested entries carry `alternative_flag` (§12.3); report shows it (§12.6) |
| 2 | mixed kinship falls through to plain theft | fix: new node `relative_mixed` → new terminal `T_KIN_MIXED` (unresolved, no conclusion) and case c09. Sources confirm only that 244条1項 needs a relation with both owner and possessor (C_H06_0719); none found decides the mixed case, so no 1項/2項 treatment is asserted (§1, §4) |
| 3 | C_T04_0521 reporter not on cited page | fix: reporter kept, URL replaced by a source that contains it (北大法学論集 74巻4・5・6号, `https://hdl.handle.net/2115/91417`); still `secondary` (§1, §4) |
| 4 | jev timeout / missing binary / non-object JSON escape | fix: `jev_ask` maps all to `RuntimeError` with fixed codes (§12.4) |
| 5 | bad case file: misleading error, maybe after paid calls | fix: `validate_case` and file-error handling before any Jev call; exit 2 (§12.5, §12.7) |
| 6 | output shows only source IDs | fix: default text report with statutes, notes, URLs; `--json` keeps JSON (§12.6, §12.7) |
| 7 | README gaps | fix: exact text in §12.9 |
| 8 | commit trailer Haiku vs plan | accept; recorded in §9; not amended |
| 9 | stdlib import test only checks top level | fix: `ast.walk` over the whole tree (§12.8) |
| 10 | encoding; live `noul` accepts `true` / `"0.9"` | fix: subprocess `encoding="utf-8", errors="replace"`, stdout/stderr `errors="backslashreplace"`, `noul` must be a JSON number (§12.4, §12.7) |
| — | live c02 gave p=0.75 = `yes_min` | thresholds and decision rule unchanged (no tuning to one run); the text report prints every p, so a boundary value is visible; README documents the observation (§12.9) |
| — | PLAN.md tracked in a possibly public repo | keep tracked: it holds no personal data, keys or absolute paths (acceptance 9/10 cover it, except the public noreply trailer address), and it is the provenance record of how each citation was verified. Whether to publish at all stays the owner's decision |

### 12.1 flowchart.json

Replace the whole file with the §4 JSON block exactly as it now stands in PLAN.md (2-space indentation is not
required; acceptance 12 compares parsed JSON). Changes against round 1, for checking only: `relative_other`
(`criteria.false`, `no` → `relative_mixed`), new node `relative_mixed` after `relative_other`, new terminal
`T_KIN_MIXED` after `T_COMPLAINT`, `C_T04_0521.url` and `.summary`.

### 12.2 cases

- In all eight existing files add `"relative_mixed": 0.02` to `stub_answers` directly after `"relative_other"`.
- In c01, c02, c04 and c07 append `"relative_mixed"` to the end of `expected.path` (terminal stays `T_THEFT`).
  c03, c05, c06, c08: `expected` unchanged.
- New file `cases/c09_mixed_kin.json` from the §6 table row c09: BASE (with `relative_mixed`) and the overrides
  `relative_close` 0.05, `relative_other` 0.05, `relative_mixed` 0.95; `expected.path` = FULL (18 ids, ending
  `"relative_mixed"`), `terminal` `"T_KIN_MIXED"`, `contested` `[]`, `flags` `[]`. Same key order and 2-space
  layout as `cases/c02_bench.json`.

### 12.3 `run` (amend)

In the contested branch, the appended dict becomes exactly
`{"node": nid, "p": p, "assumed": taken, "alternative": node[other], "alternative_flag": node.get("flags", {}).get(other)}`
(`alternative_flag` is `None` when the other branch has no flag). Nothing else in `run` changes.

### 12.4 `jev_ask` (replace the function body; add the constant after `LIVE_NOTICE`; add `import re` in alphabetical position)

```python
ERR_CODE = re.compile(r"^[a-z0-9_]{1,40}$")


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
```

### 12.5 `validate_case` (new; place directly after `compare`)

```python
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
```

### 12.6 `report` (new; place directly after `validate_case`; add the constant `JA` after `STATUS_JA`)

```python
JA = {"yes": "はい", "no": "いいえ", "contested": "争いあり"}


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
```

### 12.7 `main` (amend)

1. First statements of `main`, before building the parser:
   ```python
   for stream in (sys.stdout, sys.stderr):
       if hasattr(stream, "reconfigure"):
           stream.reconfigure(errors="backslashreplace")
   ```
2. On the `run` subparser add `rn.add_argument("--json", action="store_true")` (after the mode group).
3. Replace everything from the line `with open(args.case, encoding="utf-8") as f:` up to and including the line
   `print(json.dumps(result, ensure_ascii=False, indent=2))` with:
   ```python
       try:
           with open(args.case, encoding="utf-8") as f:
               case = json.load(f)
       except (OSError, ValueError) as e:
           print("case file error: %s: %s" % (os.path.basename(args.case), type(e).__name__),
                 file=sys.stderr)
           return 2
       cerrs = validate_case(case, fc, not args.live)
       if cerrs:
           for e in cerrs:
               print("case invalid: " + e, file=sys.stderr)
           return 2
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
       if args.json:
           print(json.dumps(result, ensure_ascii=False, indent=2))
       else:
           print(report(fc, result))
   ```
   The mismatch handling after it is unchanged. The module docstring and all other functions are unchanged.

### 12.8 tests/test_theft_flow.py (amend)

- Imports: add `import io` and `import tempfile` (alphabetical among the existing imports).
  `ALLOWED = {"argparse", "ast", "io", "json", "os", "re", "subprocess", "sys", "tempfile", "unittest", "theft_flow"}`.
- Test 3 `test_contested_records_alternative`: expected list becomes
  `[{"node": "possessed_by_other", "p": 0.55, "assumed": "yes", "alternative": "actor_possessed", "alternative_flag": None}]`.
- Test 6 `test_jev_ask_request_and_parse`: also assert the call kwargs have `encoding == "utf-8"`.
- Test 11 `test_stdlib_imports_only`: iterate `ast.walk(tree)` (every `Import`/`ImportFrom` anywhere, including
  inside functions), not only `tree.body`; the check on `name.split(".")[0]` / `module.split(".")[0]` is unchanged.
- Add these four tests (names exact). Silence stderr in 15–17 with
  `unittest.mock.patch("sys.stderr", new_callable=io.StringIO)`.
  14. `test_contested_shared_target_keeps_flag` — take a copy of c01's `stub_answers`.
      (a) set `taking_completed` to 0.5, run stub: `contested == [{"node": "taking_completed", "p": 0.5,
      "assumed": "yes", "alternative": "knowledge", "alternative_flag": "未遂（243条・43条）"}]` and `flags == []`.
      (b) fresh copy, set `diminished` to 0.5, run stub: `contested[0]["assumed"] == "no"`,
      `contested[0]["alternative_flag"] == "心神耗弱（39条2項・必要的減軽）"`, `flags == []`, and
      `"心神耗弱（39条2項・必要的減軽）" in tf.report(fc, result)`.
  15. `test_jev_ask_failures` — node = the `zaibutsu` node. With `subTest` for each row, patch
      `subprocess.run` and assert `RuntimeError` whose `str()` equals the expected text:
      | patch | expected |
      |---|---|
      | `side_effect=subprocess.TimeoutExpired(cmd=["jev", "ask"], timeout=120)` | `jev: timeout` |
      | `side_effect=FileNotFoundError()` | `jev: not_found` |
      | returns `Mock(returncode=0, stdout="[1, 2]")` | `jev: bad_output` |
      | returns `Mock(returncode=1, stdout="[]")` | `jev: exit 1` |
      | returns `Mock(returncode=0, stdout='{"answers":{"zaibutsu":{"noul":true}}}')` | `jev: bad_output` |
      | returns `Mock(returncode=0, stdout='{"answers":{"zaibutsu":{"noul":"0.9"}}}')` | `jev: bad_output` |
      | returns `Mock(returncode=0, stdout='{"answers":{"zaibutsu":{"noul":1.5}}}')` | `jev: out_of_range` |
      | returns `Mock(returncode=2, stdout='{"error":"x y/z"}')` | `jev: error` |
  16. `test_case_validation` — (a) `tf.validate_case([], fc, True)` is non-empty; (b) a copy of c01 without
      `stub_answers`: `validate_case(..., True)` non-empty and `validate_case(..., False) == []`; (c) a copy of c01
      with `expected["terminal"] = "zaibutsu"`: non-empty. (d) In a `tempfile.TemporaryDirectory()` write
      `bad.json` containing `{`, `nofacts.json` (c01 without `facts`), `noexp.json` (c01 without `expected`); for
      each of those three and a non-existent `missing.json` in the same directory, `tf.main(["run", path, "--stub"])
      == 2` (`subTest`). (e) With `subprocess.run` patched `side_effect=AssertionError`,
      `tf.main(["run", <nofacts path>, "--live"]) == 2` (no Jev call before validation).
  17. `test_report_text` — run c02 with stub, set `result["case"] = "c02"`, `result["mode"] = "stub"`,
      `text = tf.report(fc, result)`; assert `text` contains `争いあり:`, `他人の占有下か`, `刑法254条`,
      `https://www.courts.go.jp/hanrei/50088/detail2/index.html`, and the `note` of `possessed_by_other`; assert
      `"有罪" not in text` and `"無罪" not in text`.

### 12.9 README.md (exact replacements; keep every other section as it is)

Replace the body of `## 仕組み` with these two paragraphs:

```
`flowchart.json` が唯一の情報源です。閾値は `yes_min` 0.75、`no_max` 0.25 で、その間は「争いあり」になります。争いありの分岐では `if_contested` の分岐を仮定して進み、反対の分岐先を代替経路として記録します。「はい」「いいえ」の分岐先が同じノード（`taking_completed`・`diminished`）では、反対の分岐でつく付記（未遂・心神耗弱）を `alternative_flag` として記録します。

`run` は既定で日本語の報告（経路と各分岐の確率、争いありの点の条文・注・代替経路、出典の URL）を表示し、`--json` を付けると JSON を出力します。
```

Replace the body of `## 先行研究` with:

```
本リポジトリは手法の新規性を主張しません。近い先行例は次のとおりです（詳細と出典は [REFERENCES.md](REFERENCES.md)）。

- 法律論理流れ図: 加賀山茂（1986）は、吉野一らが民法の契約法を論理式と「法律論理流れ図」で表し、質疑応答で権利義務を明らかにするシステムを研究していたことを紹介しています。
- PROLEG: 佐藤健らが日本民法の要件事実論を PROLOG で実装した法的推論システムで（JURISIN 2010 ほか）、西貝吉晃・佐藤健（2020）が刑法への適用を論じています。
- Herrmann & Breitinger (2026): 刑法の検討順序を評価ノードで表し、意味判断は各ノードで局所的に行い、順序は言語モデルではなく制約モデルが管理する構想で、実装と実証評価は今後の課題とされています。
- von Cossel (2026) の Rulemapping: 決定的な論理の骨組みを保ち、モデルの判断を開かれた要件に限る方式を、オンラインのヘイトスピーチを題材に検討しています。
```

Insert a new section directly before `## 限界`:

```
## 実行例の観察

2026-11-27 に c02（ベンチの置き忘れ）を `--live` で一度実行したところ、`possessed_by_other` の確率は 0.75 で、閾値 `yes_min` とちょうど同じ値だったため「はい」と判定され、スタブで想定した「争いあり」にはなりませんでした。閾値はこの一回の結果に合わせて変更していません。Jev の推定は実行ごとに変わりうるため、報告に表示される各分岐の確率もあわせて確認してください。
```

In `## 限界` add this bullet at the end of the list:

```
- 所有者・占有者の双方と親族関係があり、その種類が異なる場合（244条1項と2項の混在）の扱いは、確認できた資料からは定まらないため、専用の終点（結論なし）に分けている
```

Replace the body of `## 検証方法` with exactly these blocks (one command per fenced block, no language tag),
in this order, then the paragraph and the final block:

```
python3 -m py_compile theft_flow.py tests/test_theft_flow.py
```
```
python3 theft_flow.py validate
```
```
python3 -m unittest discover -s tests -v
```
```
for f in cases/*.json; do python3 theft_flow.py run --stub "$f" > /dev/null || echo "NG: $f"; done
```
```
python3 theft_flow.py readme --check
```
```
python3 theft_flow.py run --stub cases/c02_bench.json
```
```
python3 theft_flow.py run --stub --json cases/c02_bench.json
```

Paragraph: `` `run --live` には、外部の `jev` CLI と Jev の API キーの設定が必要です（どちらも本リポジトリには含まれません）。事実テキストは外部 API に送信されるため、架空の事実だけを使ってください。 ``

```
python3 theft_flow.py run --live cases/c02_bench.json
```

Then run `python3 theft_flow.py readme` to regenerate both generated blocks (mermaid gains `relative_mixed` and
`T_KIN_MIXED`; the sources table gains the new C_T04_0521 URL). Do not hand-edit the generated blocks.

### 12.10 Checks and commit

Run acceptance §10 items 1–7, 9, 10 and 13–16; all must exit 0. Then one new commit (do not amend):
`git add -A && git commit` with message `Round 2: contested flags, mixed kinship, robust jev and case input, text report`,
a blank line, and `Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>`. Then items 8 and 11. Never add a
remote or push. Stop and report (command and last output lines) if any check fails twice for the same reason.
