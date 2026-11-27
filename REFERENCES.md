# 先行研究・関連する取り組み

調査日: 2026-11-27。網羅的な系統的レビューではない。

本リポジトリは、手法の新規性を主張しない。法をフローチャートや論理規則で表すこと、開かれた概念を含む
分岐だけをモデルに判断させることは、いずれも先行例がある。

## 法律の論理流れ図・論理プログラミング

- 加賀山茂「法律解釈エキスパートシステム」大阪大学大型計算機センターニュース 63号（1986）23–27頁。
  吉野一らが民法の契約法を論理式と「法律論理流れ図」で表し、質疑応答で権利義務を明らかにするシステムを
  研究していたことを紹介している。 <https://hdl.handle.net/11094/65711>
- Ken Satoh et al., "PROLEG: An Implementation of the Presupposed Ultimate Fact Theory of Japanese Civil
  Code by PROLOG Technology", JURISIN 2010.
  <https://research.nii.ac.jp/~ksatoh/juris-informatics-papers/jurisin2010-ksatoh.pdf>
- Ken Satoh, "PROLEG: Practical Legal Reasoning System", in *Prolog: The Next 50 Years*, Springer, 2023,
  pp. 277–283. <https://doi.org/10.1007/978-3-031-35254-6_23>
- 西貝吉晃（Nishigai Yoshiaki）・佐藤健「PROLEGを用いた『裁判規範としての刑法』のプログラミング」
  Information Network Law Review 19 (2020) 81–120頁。刑法への適用。
  <https://doi.org/10.34374/inlaw.19.0_81>

## 刑法の検討順序をノード化し、局所的にモデルで判断する構想（本件に近い）

- Jessica Herrmann, Frank Breitinger, "Embedding Doctrinal Evaluation Logic in Legal AI: A Constraint-Based
  Model of Criminal Offence Evaluation", RELAF 2026（CEUR-WS Vol-4253）。刑法の検討順序を評価ノードで表し、
  意味判断は各ノードで局所的に行い、順序は言語モデルではなく制約モデルが管理する構想。実装と実証評価は
  今後の課題とされている。 <https://ceur-ws.org/Vol-4253/paper8.pdf>
- Oskar von Cossel, "Beyond Imperfect Alternatives with Rulemapping: A Neuro-Symbolic Case Study on Online
  Hate Speech", arXiv:2605.16280 (2026)。決定的な論理の骨組みを保ち、モデルの判断を開かれた要件に限る方式。
  <https://arxiv.org/abs/2605.16280>

## 刑法と大規模言語モデル

- 今井伊織ほか「生成AIを用いた刑事裁判例の分析支援 — 構成要件該当事実の抽出手法の検討」人工知能学会論文誌
  40巻4号 (2025)。 <https://www.jstage.jst.go.jp/article/tjsai/40/4/40_40-4_B-O121/_article/-char/ja>
- Kepu Zhang et al., "Beyond Guilt: Legal Judgment Prediction with Trichotomous Reasoning", arXiv:2412.14588
  (2024)。構成要件該当性・違法性・責任の三段階の推論を扱う。 <https://arxiv.org/abs/2412.14588>
- Huanghai Liu et al., "JUREX-4E: Juridical Expert-Annotated Four-Element Knowledge Base for Legal
  Reasoning", arXiv:2502.17166 (2025)。モデルが生成した要件分解は不完全になりがちと報告している。
  <https://arxiv.org/abs/2502.17166>

## 公開されている実装例

- kazuhitogo/criminal-law-agent。刑法第2編をオントロジー化し、相談文から該当しうる罪名と構成要件の充足状況を
  示すエージェント。 <https://github.com/kazuhitogo/criminal-law-agent>

## 調査の範囲と限界

- ウェブ検索、arXiv・J-STAGE・CiNii などの該当ページ、X の直近7日間の検索（5クエリ）で確認した。X には
  直接該当する投稿は見つからなかった。過去の投稿は調べていない。
- 多くの文献は要旨または冒頭部分のみを確認しており、本文は精読していない。
- 紙の書籍（例: 吉野一編の法律エキスパートシステム関連書）は未確認。引用して論じる前に原典にあたること。
