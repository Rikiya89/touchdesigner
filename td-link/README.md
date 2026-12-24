# TD-Link · 0.1.0 alpha

Local TouchDesigner CLI for Codex. Standard Python library only. Experimental.
Six mock tests pass. Live TouchDesigner, Windows and macOS validation pending.

## 初回セットアップ

同じPC・同じユーザーで Python 3.9 以上と TouchDesigner を使用します。
Windows は必要に応じて python を py、macOS は python3 に読み替えてください。
ターミナルはこの td-link ディレクトリで開きます。

1. TouchDesigner で新規プロジェクトを開き、/project1 があることを確認します。
2. `python td.py setup` が表示する1行を確認し、Dialogs → Textport に貼って実行します。
3. タイムラインを再生し、ターミナルで以下を実行します。

~~~sh
python td.py status
python smoke.py
~~~

空の専用COMP内に Noise → Blur → Null を作り、Periodの再読込、PNGヘッダ、TOPエラーを確認します。
PASS の後のパスから画像を開けます。再実行には空のラボが必要です。自動保存しません。

## Codex

このディレクトリで `codex` を起動して以下を指示します。

> TD-Linkで現在の構成を確認。空ならデモを作成し、noise1のperiodを5に変更。
> out1をキャプチャして、画像とエラーを確認して。

Codexの実行環境からホーム内の .td-link-alpha への読み書きが必要です。
アクセス制限がある場合は同じユーザーのローカル端末で先に動作確認してください。

## Commands

Run setup once in a fresh project, paste the printed line in Textport, press Play.
Use either smoke.py or these individual commands on an empty lab.

~~~sh
python td.py status
python td.py list
python td.py create noiseTOP noise1
python td.py create nullTOP out1
python td.py connect noise1 out1
python td.py inspect noise1
python td.py set noise1 period 3
python td.py capture out1
python td.py errors
~~~

- Supported TOPs: noiseTOP, blurTOP, nullTOP, levelTOP, constantTOP. Maximum 32.
- Short names start with a lowercase letter. Use lowercase ASCII, numbers and underscores.
- Numeric constants only. Inspect for supported parameters. Connections use free input 0.
- Exit 0 on success. Runtime responses use JSON. Setup prints Python for manual installation.
- No remote Python, project save, deletion or external network access via the CLI.
- Offline tests: `python -m unittest -v`. These use mock operators and real local file I/O.

## 制限と停止方法

同時に有効にするラボはPCの同一ユーザーにつき1つだけです。複数開くと別のプロジェクトが
リクエストを処理する可能性があります。信頼できる個人環境専用です。
同じユーザー権限のプログラムも操作できます。ホームの .td-link-alpha に一時JSONとPNGを置きます。
PNGは自動削除されません。タイムアウト時は list で結果を確認してください。
停止は /project1/td_link_lab/td_link_bridge の Active をオフにします。
保存したプロジェクトにはブリッジも残るため、共有前にこのDATを取り除いてください。
試作を破棄する場合は新規プロジェクトを保存せずに閉じます。
