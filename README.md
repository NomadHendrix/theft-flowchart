# 窃盗罪フローチャート（Jev 駆動・思考実験）

## これは何か

刑法235条（窃盗罪）の検討順をフローチャートにし、各分岐で「事実がその要件にあたるか」を Jev に確率で尋ねる思考実験です。判断が割れる分岐は「争いあり」として示し、条文・判例と代替経路を添えます。結論（有罪・無罪）は出しません。

## 法的助言ではありません

実在の事件や相談に使わないでください。法令は 2026-11-27 時点の条文に基づき、拘禁刑は 2025-06-01 の施行から適用されています。判例は要旨の要約であり、網羅的ではありません。

## プライバシーの注意

`run --live` は事実テキストを Jev の外部 API に送信します。架空の事実だけを入力してください。実名・住所・連絡先・実際の出来事を書かないでください。

## 仕組み

`flowchart.json` が唯一の情報源です。閾値は `yes_min` 0.75、`no_max` 0.25 で、その間は「争いあり」になります。争いありの分岐では `if_contested` の分岐を仮定して進み、反対の分岐先を代替経路として記録します。

## フローチャート

<!-- BEGIN GENERATED: mermaid -->
```mermaid
flowchart TD
  zaibutsu{"財物か（有体物・電気）"}
  zaibutsu -->|はい| not_realty
  zaibutsu -->|いいえ| T_NOT_ZAIBUTSU
  not_realty{"動産か（不動産でない）"}
  not_realty -->|はい| owned_by_other
  not_realty -->|いいえ| X_235_2
  owned_by_other{"他人の所有物か"}
  owned_by_other -->|はい| possessed_by_other
  owned_by_other -->|いいえ| own_but_possessed
  own_but_possessed{"自己の物だが他人が占有（242条）"}
  own_but_possessed -->|はい| robbery_means
  own_but_possessed -->|いいえ| T_OWN_PROPERTY
  possessed_by_other{"他人の占有下か"}
  possessed_by_other -->|はい| robbery_means
  possessed_by_other -->|いいえ| actor_possessed
  actor_possessed{"行為者自身が占有していたか"}
  actor_possessed -->|はい| X_252
  actor_possessed -->|いいえ| X_254
  robbery_means{"暴行・脅迫による取得か"}
  robbery_means -->|はい| X_236
  robbery_means -->|いいえ| fraud_means
  fraud_means{"欺罔による交付か"}
  fraud_means -->|はい| X_246
  fraud_means -->|いいえ| taking_started
  taking_started{"窃取に着手したか"}
  taking_started -->|はい| taking_completed
  taking_started -->|いいえ| T_NOT_STARTED
  taking_completed{"占有が移転したか（既遂）"}
  taking_completed -->|はい| knowledge
  taking_completed -->|いいえ| knowledge
  knowledge{"故意（事実の認識）"}
  knowledge -->|はい| exclusion_intent
  knowledge -->|いいえ| T_NO_KNOWLEDGE
  exclusion_intent{"権利者排除意思"}
  exclusion_intent -->|はい| utilization_intent
  exclusion_intent -->|いいえ| T_USE_ONLY
  utilization_intent{"利用処分意思"}
  utilization_intent -->|はい| justification
  utilization_intent -->|いいえ| X_261
  justification{"違法性阻却事由"}
  justification -->|はい| T_JUSTIFIED
  justification -->|いいえ| under14
  under14{"14歳未満か（41条）"}
  under14 -->|はい| T_UNDER14
  under14 -->|いいえ| insanity
  insanity{"心神喪失か（39条1項）"}
  insanity -->|はい| T_INSANE
  insanity -->|いいえ| diminished
  diminished{"心神耗弱か（39条2項）"}
  diminished -->|はい| relative_close
  diminished -->|いいえ| relative_close
  relative_close{"配偶者・直系血族・同居の親族か（244条1項）"}
  relative_close -->|はい| T_EXEMPT
  relative_close -->|いいえ| relative_other
  relative_other{"その他の親族か（244条2項）"}
  relative_other -->|はい| T_COMPLAINT
  relative_other -->|いいえ| T_THEFT
  T_THEFT(["窃盗罪（235条）検討経路の終点"])
  T_NOT_ZAIBUTSU(["財物にあたらない"])
  X_235_2(["不動産侵奪罪（235条の2）へ"])
  T_OWN_PROPERTY(["他人の財物にあたらない"])
  X_252(["横領罪（252条・253条）へ"])
  X_254(["遺失物等横領罪（254条）へ"])
  X_236(["強盗罪（236条）へ"])
  X_246(["詐欺罪（246条）へ"])
  T_NOT_STARTED(["実行の着手なし"])
  T_NO_KNOWLEDGE(["故意なし（38条1項）"])
  T_USE_ONLY(["権利者排除意思なし（使用窃盗）"])
  X_261(["毀棄・隠匿の罪（259条・261条など）へ"])
  T_JUSTIFIED(["違法性阻却"])
  T_UNDER14(["14歳未満（41条）"])
  T_INSANE(["心神喪失（39条1項）"])
  T_EXEMPT(["刑の免除（244条1項）"])
  T_COMPLAINT(["親告罪（244条2項）"])
```
<!-- END GENERATED: mermaid -->

## 出典

条文は e-Gov 法令検索で、判例は裁判所ウェブサイトの裁判例検索で確認したもの（原典確認）と、二次資料でしか確認できなかったもの（二次資料のみ）を区別して掲載しています。最判昭和32年11月8日など確認できなかった判例は載せていません。

<!-- BEGIN GENERATED: sources -->
| ID | 裁判所・日付・種別 | 事件番号 | 掲載 | 検証 | URL |
|---|---|---|---|---|---|
| S_EGOV | 2026-11-27 取得 法令 | — | 刑法（明治四十年法律第四十五号）e-Gov法令検索 | 法令 | https://laws.e-gov.go.jp/law/140AC0000000045 |
| S_MOJ_KOKINKEI | 2025-06-01 施行 法務省の案内 | — | 刑法等の一部を改正する法律（令和4年法律第67号） | 法令 | https://www.moj.go.jp/KANBOU/KOHOSHI/no89/3.html |
| C_H16_0825 | 最高裁判所第三小法廷 平成16年8月25日 決定 | 平成16(あ)882 | 刑集58巻6号515頁 | 原典確認 | https://www.courts.go.jp/hanrei/50088/detail2/index.html |
| C_H01_0707 | 最高裁判所第三小法廷 平成元年7月7日 決定 | 昭和59(あ)1168 | 刑集43巻7号607頁 | 原典確認 | https://www.courts.go.jp/hanrei/50313/detail2/index.html |
| C_S26_0713 | 最高裁判所第二小法廷 昭和26年7月13日 判決 | 昭和26(れ)347 | 刑集5巻8号1437頁 | 原典確認 | https://www.courts.go.jp/hanrei/56799/detail2/index.html |
| C_S55_1030 | 最高裁判所第二小法廷 昭和55年10月30日 決定 | 昭和55(あ)1081 | 刑集34巻5号357頁 | 原典確認 | https://www.courts.go.jp/hanrei/50215/detail2/index.html |
| C_H16_1130 | 最高裁判所第二小法廷 平成16年11月30日 決定 | 平成16(あ)761 | 刑集58巻8号1005頁 | 原典確認 | https://www.courts.go.jp/hanrei/50087/detail2/index.html |
| C_S40_0309 | 最高裁判所第二小法廷 昭和40年3月9日 決定 | 昭和39(あ)2131 | 刑集19巻2号69頁 | 原典確認 | https://www.courts.go.jp/hanrei/51760/detail2/index.html |
| C_H20_0218 | 最高裁判所第一小法廷 平成20年2月18日 決定 | 平成19(あ)1230 | 刑集62巻2号37頁 | 原典確認 | https://www.courts.go.jp/hanrei/35770/detail2/index.html |
| C_T04_0521 | 大審院 大正4年5月21日 判決 | — | 刑録21輯663頁（二次資料の記載。原典未照合） | 二次資料のみ | https://law-lib.jp/subjects/3/precedents/1288 |
| C_H06_0719 | 最高裁判所第二小法廷 平成6年7月19日 決定 | — | — | 二次資料のみ | https://law-lib.jp/subjects/3/precedents/1290 |
<!-- END GENERATED: sources -->

## 先行研究

本リポジトリは手法の新規性を主張しません。法律論理流れ図（吉野一らの研究、1980年代）、PROLEG（刑法への適用を含む）、Herrmann & Breitinger (2026)、von Cossel の Rulemapping (2026) が近い先行例です。詳しくは [REFERENCES.md](REFERENCES.md) を参照してください。

## 限界

- 中止犯（43条ただし書）・共犯・罪数・期待可能性・違法性の意識は扱わない
- 242条の解釈には学説の対立（本権説と占有説）があり、ここでは扱わない
- 量刑は扱わない
- 各ノードの確率は Jev の推定であり、判例の結論ではない
- 争いありの閾値は恣意的である
- 一つの分岐ずつ独立に尋ねるため、分岐間の整合は保証されない

## 検証方法

```
python3 theft_flow.py validate
```

```
python3 -m unittest discover -s tests -v
```

```
python3 theft_flow.py readme --check
```

```
python3 theft_flow.py run --stub cases/c02_bench.json
```

## ライセンス（未定）

候補として、コードは MIT または Apache-2.0、文章（README・ノード文）は CC BY 4.0 を挙げます。決定はリポジトリの所有者が行います。現時点では LICENSE ファイルはありません。
