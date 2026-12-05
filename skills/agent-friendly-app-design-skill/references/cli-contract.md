# CLI 契約（詳細）

SKILL.md の「契約の要点」の詳細版。プラットフォームを問わず、機械経路（CLI／API／Intent など）はこの契約に揃える。

## 1. コマンド構成

- 基本形：`status` `list` `get` `create` `update` `delete` `run` `history` `export` `import` `doctor` `verify` `schema`。アプリに無い操作は作らない。
- `seed` と `reset --test-data` はテスト用。本番データに対しては実行できないようガードする（本番判定は設定で明示し、曖昧なら拒否）。
- `schema` は全コマンドの入出力スキーマ（JSON Schema）、フラグ、終了コード、エラーコードを返す。MCP のツール定義、`agent-manifest.json`、ガイドのコマンド表はここから生成する。

## 2. 共通フラグ

| フラグ | 付ける対象 | 意味 |
| --- | --- | --- |
| `--json` | 全コマンド | 機械可読出力。人間向けは `--human`。同じ出力に両形式を混ぜない |
| `--dry-run` | 書き込み系 | 変更せず「何がどう変わるか」を返す。dry-run 自体は副作用ゼロ |
| `--yes` | 破壊的操作 | 確認の代わり。非対話では必須 |
| `--idempotency-key <key>` | 再試行で重複が起きる書き込み | 冪等キー。読み取りには付けない |
| `--timeout <sec>` | 長くなり得るコマンド | 超過したら exit 6。処理が途中で止まった場合の状態を `details` に返す |

- 付けないコマンドにそのフラグが渡されたら、黙って無視せず `unsupported_flag`（exit 1）で失敗させる。

## 3. 出力の包み

成功：

```json
{"ok": true, "data": {}, "meta": {"schema_version": 1, "request_id": "01J...", "truncated": false, "next_cursor": null}}
```

失敗：

```json
{"ok": false, "error": {"code": "not_found", "message": "...", "retryable": false, "details": {}}, "meta": {"schema_version": 1, "request_id": "01J..."}}
```

- 標準出力には結果の JSON だけを出す。ログ、進捗、警告は標準エラーへ。
- エラーコードは文字列定数で安定させる。メッセージは人間向けで、機械は `code` だけを見る。
- 日時は ISO 8601＋タイムゾーン。単位はフィールド名か単位フィールドで明示する。相対表現（「さっき」「3 件目」）を機械向け出力に使わない。
- ID は再利用しない UUID か ULID。表示名や並び順を ID の代わりにしない。読み込みで ID を振り直す場合は旧 ID と新 ID の対応を結果に含める。
- スキーマは版数を持つ。互換を壊す変更は版数を上げ、移行方法をガイドに書く。追加（新フィールド）は互換とみなし、既存クライアントが未知フィールドを無視できる前提にする。

## 4. 終了コードとエラーコード

| 終了コード | 意味 | 代表エラーコード | retryable |
| --- | --- | --- | --- |
| 0 | 成功 | — | — |
| 1 | 入力誤り | `invalid_argument` `unsupported_flag` `confirmation_required` | 不可 |
| 2 | アプリ側の失敗 | `internal_error` `dependency_unavailable` | 場合による |
| 3 | 権限不足 | `permission_missing` `scope_denied` | 不可 |
| 4 | 対象なし | `not_found` | 不可 |
| 5 | 競合・前提条件違反 | `conflict` `version_mismatch` `idempotency_key_reuse` `precondition_failed` | 再取得後なら可 |
| 6 | タイムアウト | `timeout` | 可（状態確認後） |
| 7 | 部分成功 | `partial_failure` | 項目ごとに判断 |

- 部分成功（一括操作）では `data` に項目ごとの成否を入れ、成功分を失敗扱いにしない。
- `retryable` は「同じ要求をそのまま再送してよいか」を表す。

## 5. 非対話の保証

- 標準入力が端末でないとき、確認・選択・パスワードなどの入力待ちに入らない。`--yes` が無ければ `confirmation_required`（exit 1）で即失敗する。
- 自動実行で確認を省くのは `--yes` だけ。環境変数などの暗黙の既定で確認を外さない。

## 6. 大きな出力の扱い

- `list` と `history` は `--limit`（既定値と上限を決める）、`--cursor`、`--fields`（返す項目の絞り込み）、必要に応じて `--since`／フィルタを持つ。
- 上限で切ったら `meta.truncated: true` と `meta.next_cursor` を返す。黙って切り捨てない。
- 1 レスポンスの目安は数千行ではなく数十〜数百件。一覧は要約、詳細は `get` で取る二段構えにする。

## 7. 冪等性

- 同じ `--idempotency-key`＋同じ内容 → 最初の結果をそのまま返す（二重に作らない）。
- 同じキー＋違う内容 → `idempotency_key_reuse`（exit 5）で失敗する。
- キーと結果は保持期間を決めて保存する（目安 24 時間以上）。期間をガイドに書く。

## 8. 競合制御

- GUI と機械経路は同じデータを書く。更新対象は `version`（または `etag`）を持ち、`update`／`delete` は `--if-version <v>` を受ける。不一致は `version_mismatch`（exit 5）。
- 保存先が単一ファイルや SharedPreferences などの場合は、書き込みをサービス層のロックで直列化する。

## 9. 長い処理

- 時間がかかる処理はジョブ ID を返して即座に戻り、`status --job <id>` で進捗・結果を追えるようにする。同期で黙って待たせない。

## 10. 合格基準

- `--help` だけで典型フロー（確認 → ドライラン → 実行 → 検証）が分かる。
- 上記の出力形式が全コマンドで同じである（`schema` の出力と実装が一致する）。
