# Agent-Friendly App Design Skill

自作アプリを AI エージェントが GUI を叩かずに確実に操作・検証できるようにするための、AI エージェント用スキルです。

「サービスは CLI 経由を第一経路にする」という運用の考え方を、自作アプリ側の設計にも広げるための正本です。GUI と同じ芯（サービス層）を CLI / JSON / MCP にも開くことで、AI が「読み取れる、操作できる、結果を確認できる、失敗しても壊れない」状態を作ります。

## 特徴

- **到達レベル L0〜L4**：GUI のみ（L0）から自律運用（L4）まで。既定の目標は L2 で、全アプリを最初から最高レベルにしない
- **操作カタログが正本**：全操作を棚卸しし、機械経路か人間専用かを先に決めてから実装する（テンプレート付き）
- **CLI 契約**：サブコマンド、共通フラグ、統一した終了コード（競合・タイムアウト・部分成功を含む）、JSON の成功・失敗形式、安定 ID、ページネーション、非対話の保証、冪等性、楽観ロック、`schema` による自己記述
- **セキュリティ**：出力内の自由記述を信頼しないデータとして扱う（プロンプトインジェクション対策）、秘密情報の入出力、最小権限、監査ログ、公開範囲
- **検証可能性**：ドライラン、`verify`、テスト用シードとリセット、決定的モード、履歴による結果回収
- **MCP 層**：CLI の上に被せる AI 専用の玄関。読み取りは読み取り専用ツール、注釈で破壊性を表し、スキーマは CLI 側を単一の正本にする。レベルとは独立の層
- **SDK 層は作らないのが既定**：作る条件を 3 つに限定し、作る場合も主言語 1 つだけ
- **GUI しかない機能の正直な仕分け**：機械化できる（A）／画面まで案内（B）／人間専用（C）
- **後付け手順**：既存アプリは読み取りから段階的に。書き込み経路を開く前に承認ゲートを置く

## 構成

| ファイル | 内容 |
| --- | --- |
| `skills/agent-friendly-app-design-skill/SKILL.md` | スキル本体（核、到達レベル、契約の要点、セキュリティ、進め方） |
| `references/cli-contract.md` | CLI 契約の詳細（フラグ、出力、終了コード、非対話、ページネーション、冪等性、競合制御） |
| `references/security.md` | セキュリティ（インジェクション、秘密情報、権限、監査ログ、公開範囲） |
| `references/mcp-and-sdk.md` | MCP 層と SDK 層 |
| `references/checklist.md` | 監査〜実装のチェックリスト |
| `references/platform-patterns.md` | Android / Flutter / Web / スクリプト別の実現方法と MCP の置き方 |
| `references/kikkake-worked-example.md` | 実アプリへの机上監査の例 |
| `templates/agent-operations-template.md` | 操作カタログの雛形 |
| `templates/agent-guide-template.md` | AI 向けガイド（AGENT_GUIDE）の雛形 |
| `templates/agent-manifest.template.json` | 機械可読な目録の雛形 |
| `scripts/validate_manifest.py` | マニフェストの検証（標準ライブラリのみ） |
| `scripts/check_sync.py` | `SKILL.md` と `skill.yaml` の description 同期検査 |
| `evals/evals.json` | 発動すべき／すべきでない依頼例と期待動作 |
| `skill.yaml` / `agents/openai.yaml` | Muse／Codex 用の定義（任意） |

## インストール

このリポジトリを取得し、`skills/agent-friendly-app-design-skill/` をフォルダごとスキルの保存先に置きます。本体と補助資料を同じフォルダに入れておくと、チェックリストやテンプレートを参照できます。

| ツール | 個人用保存先の例 |
| --- | --- |
| Codex、Cursor、Devin Local、Gemini CLI | `~/.agents/skills/` |
| GitHub Copilot CLI / VS Code | `~/.agents/skills/` または `~/.copilot/skills/` |
| Antigravity | `~/.gemini/config/skills/` |
| Claude Code | `~/.claude/skills/` |

保存先は各ツールの版によって変わるため、**導入前に各ツールの公式ドキュメントで確認してください**（この表は作者が公式情報で再確認していない箇所を含みます）。

```sh
git clone --depth 1 https://github.com/TaigaShinohara/agent-friendly-app-design-skill.git
mkdir -p "$HOME/.agents/skills"
cp -R agent-friendly-app-design-skill/skills/agent-friendly-app-design-skill "$HOME/.agents/skills/"
```

導入後は新しいチャットを開いて呼び出します。GitHub.com 上の Copilot で使うプロジェクトでは、そのプロジェクトの `.github/skills/` にスキルを追加します。

## 使い方

「このアプリを AI が操作できるように、まず CLI で読み取れる機能を監査して」などと依頼します。明示的に使う場合は Codex で `$agent-friendly-app-design-skill`、Antigravity・Cursor・Claude Code で `/agent-friendly-app-design-skill` を入力します。新規アプリの設計と既存アプリの監査に使えます。

## 検証の状況

- Android アプリ「きっかけ」（TaigaShinohara/kikkake）への**机上監査**を 1 件作成しています（現状 L0 の判定、弱点の特定、段階計画）。実装と実機確認は未実施で、実現性が未確認の点は「要確認」と明記しています。詳細は [きっかけの机上監査](skills/agent-friendly-app-design-skill/references/kikkake-worked-example.md)。
- `evals/evals.json` に、発動すべき依頼と発動すべきでない依頼を載せています。
- `python3 skills/agent-friendly-app-design-skill/scripts/validate_manifest.py <manifest>` と `scripts/check_sync.py` は動作確認済みです。

## 開発メモ

- `description` の正本は `SKILL.md` の frontmatter です。`skill.yaml` と揃え、`scripts/check_sync.py` で検査します。

## License

MIT License
