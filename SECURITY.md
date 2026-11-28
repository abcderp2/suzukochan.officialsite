# セキュリティ方針

## このサイトにAPIキーは不要です

鈴子ちゃん公式サイトは、HTML、CSS、画像をGitHub Pagesで配信する静的サイトです。OpenAI APIキーを含むAPIキー、アクセストークン、パスワード、クラウド認証情報は、開発、公開、保守のどの作業にも使用しません。

AIへ保守を依頼するときも、APIキーやパスワードを会話、Issue、Pull Request、コード、画像、設定ファイルへ貼り付けないでください。GitHub連携が必要な場合は、サービスの正式な権限画面から必要最小限の権限だけを許可します。

## 自動検査

Pull Requestとmainへのpushでは、次の読み取り専用検査を実行します。

- `python3 -I scripts/workflow_policy.py`
- `python3 -I scripts/check_site.py`
- `python3 -I scripts/check_static_headers.py`
- `python3 -I scripts/security_audit.py --history`

mainブランチの必須ステータス検査`check`は、上記4つを同じジョブ内で実行します。どれか1つでも失敗した場合は必須検査が失敗し、マージできません。独立した`Security audit`ワークフローも追加確認として維持します。

`workflow_policy.py`は、リポジトリ内のGitHub Actionsについて、権限が`contents: read`だけであること、外部Actionや再利用ワークフローを使わないこと、秘密情報や暗黙の`GITHUB_TOKEN`を参照しないこと、`pull_request_target`などの高リスクなトリガーを使わないこと、`run`内へGitHub式を直接展開しないこと、厳格なbash設定とタイムアウトが維持されていることを検査します。

`check_static_headers.py`は、GitHub Pagesの静的HTMLで実効性のない`http-equiv`指定（`Permissions-Policy`、`Feature-Policy`、`X-Frame-Options`、`Strict-Transport-Security`、`X-Content-Type-Options`、`Referrer-Policy`、`Cross-Origin-Opener-Policy`、`Cross-Origin-Embedder-Policy`、`Cross-Origin-Resource-Policy`）が追加されていないことを確認します。CSPディレクティブ自体の検証は`scripts/check_site.py`に一本化しています。

`security_audit.py`は、現在のファイルと取得済みのGit履歴を調べ、OpenAI、GitHub、AWS、Google、Slack、npm、Stripeなどの既知の認証情報形式、秘密鍵、認証情報らしい代入、危険なファイル名を検出します。検出時は値を表示せず、種類、場所、照合用の短いハッシュだけを出力します。

外部Action、外部パッケージ、有料APIは使用しません。Python標準ライブラリとGitだけで動作します。

## 静的ホスティング上の制約

GitHub Pagesの静的ファイルだけでは、任意のHTTPレスポンスヘッダーを自由に設定できません。Content Security Policyはmeta要素で適用可能な指示だけをHTMLで維持しますが、仕様上`<meta http-equiv="Content-Security-Policy">`では`frame-ancestors`、`report-uri`、`report-to`、`sandbox`などのディレクティブがブラウザに無視されるため、HTML側へ誤って追加しません（`scripts/check_site.py`でも禁止しています）。

同様に、`Permissions-Policy`、`X-Frame-Options`、`Strict-Transport-Security`、`X-Content-Type-Options`、`Referrer-Policy`（注: Referrer制御にはHTML標準の`<meta name="referrer" content="no-referrer">`を使用しており、`http-equiv="Referrer-Policy"`は無効）等のHTTPレスポンスヘッダーも`<meta http-equiv>`で代替できないため追加しません（`scripts/check_static_headers.py`で検出します）。

現在のサイトはカメラ、マイク、位置情報、決済、USBなどの端末APIを使用しません。これらを将来追加する場合や、HTTPレスポンスヘッダー（`frame-ancestors`等を含む）による防御が必要になる場合は、ヘッダーを設定できる配信環境を先に検討します。効いていないヘッダー相当のmeta要素を防御として表示しません。

## 誤って秘密情報を公開した場合

ファイルを削除するだけでは、Git履歴やフォークに値が残る可能性があります。次の順序で対応します。

1. 該当サービスの管理画面で、漏えいしたキーやトークンを直ちに無効化します。
2. 必要な場合だけ新しい認証情報を発行し、公開リポジトリには保存しません。
3. 公開中のファイルから値を削除します。
4. Git履歴からの除去が必要か確認し、履歴を書き換える場合は事前にバックアップと影響範囲を確認します。
5. 自動検査を再実行し、同じ種類の値が残っていないことを確認します。

履歴を書き換えても、無効化していない認証情報の安全性は戻りません。最初に無効化します。

## 脆弱性の報告

秘密情報そのものを公開Issueへ書かないでください。GitHubのSecurityタブに非公開の脆弱性報告機能が表示される場合は、その機能を使用します。非公開報告が使えない場合は、公開Issueには再現に必要な最小限の情報だけを書き、キー、トークン、個人情報、未公開画像、悪用可能な詳細は伏せます。

対象は、このリポジトリの公開サイト、GitHub Actions、保守用検査コードです。外部SNS、GitHub、ブラウザ、端末、外部サービス自体の問題は各サービスの窓口へ報告します。

## 保守時の原則

- 変更は専用ブランチとPull Requestにまとめます。
- ワークフロー（`check-site.yml`、`security-audit.yml`）の`pull_request`チェックアウトは、外部フォークからのPRを想定せず同一リポジトリ内のブランチからのPRを前提としています。
- Actionsの権限は`contents: read`だけを使用します。
- 外部Actionと再利用ワークフローを追加せず、必要な処理はリポジトリ内のコードとrunner標準機能で実行します。
- GitHub式は`run`へ直接埋め込まず、必要な値は`env`経由でシェルへ渡します。
- `pull_request_target`、`repository_dispatch`、`workflow_run`を保守用ワークフローへ追加しません。
- JavaScript、外部CDN、分析タグ、広告、フォーム、バックエンド、API接続を安易に追加しません。
- 変更前のコミットを記録し、問題時はPull RequestのSquashコミットをRevertします。
