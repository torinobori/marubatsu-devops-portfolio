# 〇×ゲーム Webアプリケーション（CI/CD & AWSインフラ構築ポートフォリオ）

![CI Pipeline](https://github.com)

Python（Flask / SQLAlchemy）で実装した〇×ゲームをDockerコンテナ化し、GitHub ActionsによるCI（自動テスト・ビルド検証）を経て、自ら設計・構築したAWS環境（VPC / EC2）上で公開したDevOpsポートフォリオです。

## 1. アプリケーション概要
* **対戦モード選択：** 対人戦（PvP）および対コンピュータ戦（PvE）に対応
* **CPU思考アルゴリズム：** リーチ時の勝利優先、相手リーチ時の阻止、中央・角の優先配置を実装
* **戦績管理（DB連携）：** SQLAlchemy（SQLite）を用いて対戦結果を勝ち点制（勝:3点 / 引分:1点 / 負:0点）で永続化し、直近5件の履歴を画面に表示

---

## 2. システム・インフラ構成図

```mermaid
flowchart LR
    User([ユーザーブラウザ]) -->|HTTP :80| IGW[Internet Gateway]
    
    subgraph AWS [AWS Cloud - ap-northeast-1]
        subgraph VPC [Custom VPC: 10.0.0.0/16]
            subgraph PublicSubnet [Public Subnet: 10.0.1.0/24]
                SG[Security Group<br/>HTTP:80 / SSH:22]
                subgraph EC2 [EC2: Amazon Linux 2023]
                    Docker[Docker Container<br/>Flask :5000 + SQLite]
                end
            end
        end
    end

    IGW --> SG --> Docker

    Dev([開発者]) -->|git push| GitHub[GitHub Repository]
    GitHub -->|Trigger| GHA[GitHub Actions<br/>1. pytest 自動テスト<br/>2. docker build 検証]
    EC2 -.->|git clone / build| GitHub
```

---

## 3. 使用技術スタック

| カテゴリ | 技術・サービス | 用途・選定理由 |
| :--- | :--- | :--- |
| **言語・Web** | Python 3.12 / Flask | 軽量でロジック分離がしやすく、API・画面遷移をシンプルに実装するため採用 |
| **データベース** | SQLite / SQLAlchemy | ORMによる安全なDB操作と、軽量な戦績データ永続化のため採用 |
| **テスト・CI** | pytest / GitHub Actions | 勝敗判定・CPUロジック・DB結合の品質担保と、Dockerビルド検証の自動化 |
| **コンテナ** | Docker | 環境依存を排除し、ローカルとAWS本番環境で同一の動作を保証するため採用 |
| **クラウド** | AWS (VPC / EC2 / SG / IGW) | ネットワーク設計（CIDR分割・ルート制御・FW設定）からサーバー構築までを一貫して実践 |

---

## 4. 工夫した点・こだわり（設計のポイント）

1. **関心の分離とテスト容易性の向上（リファクタリング）**
   * 当初CLI（コンソール）版として作成したコードを、Web層（`app.py`）・ゲームロジック層（`game.py`）・DB層（`db.py`）に分割しました。これにより、UIに依存しない単体テスト（`pytest`）を網羅的に記述できるようになりました。
2. **多層防御を意識した入力バリデーション**
   * フロントエンド（HTMLの `disabled` 属性）での誤操作防止に加え、バックエンド（Flaskの型指定ルーティングおよび `game.py` 内の座標・重複チェック）でも不正リクエストを弾く設計としています。
3. **Dockerイメージの最適化とセキュリティ配慮**
   * `Dockerfile` では依存ライブラリ（`requirements.txt`）を先にコピーしてビルドキャッシュを有効化しました。また、`.dockerignore` を設定し、ローカルのDBファイルやGit履歴、キャッシュ等がコンテナ内に混入するのを防いでいます。
4. **ゼロからのAWSネットワーク構築とセキュリティ設定**
   * デフォルトVPCを使用せず、CIDR設計（`10.0.0.0/16` / `10.0.1.0/24`）からInternet Gateway・ルートテーブルの紐付けまで手動で構築しました。
   * セキュリティグループでは公開用のHTTP（80番）のみを全開放し、管理用のSSH（22番）は管理者IPに限定。コンテナ起動時はポートフォワーディング（`-p 80:5000`）と自動再起動ポリシー（`--restart always`）を設定し、可用性を高めています。

---

## 5. ディレクトリ構成

```text
marubatsu-devops-portfolio/
├── .github/
│   └── workflows/
│       └── ci.yml          # GitHub Actions ワークフロー（pytest & Dockerビルド検証）
├── tests/
│   └── test_game.py        # 単体テスト・Web/DB統合テスト
├── templates/
│   └── index.html          # フロントエンド画面
├── app.py                  # Flask Webサーバー・ルーティング
├── game.py                 # 〇×ゲーム進行・勝敗判定・Computer思考ロジック
├── db.py                   # SQLAlchemy モデル定義・CRUD処理
├── requirements.txt        # Python依存パッケージ
├── Dockerfile              # コンテナイメージ定義
└── .dockerignore           # コンテナビルド時の除外設定
```

---

## 6. ローカル環境での起動方法（Docker）

```bash
# リポジトリのクローン
git clone https://github.com
cd marubatsu-devops-portfolio

# Dockerイメージのビルドと起動
docker build -t marubatsu-game .
docker run -d -p 5000:5000 --name marubatsu-local marubatsu-game

# ブラウザで http://localhost:5000 にアクセス
```
