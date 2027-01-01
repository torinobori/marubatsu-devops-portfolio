import os
import sys

# ルートディレクトリのモジュールをインポートできるようにパスを追加
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import app
import db
from game import CircleCrossGame, Computer
import pytest


class TestCircleCrossGame:
  mark = {0: '○', 1: '☓'}

  # 全8パターンの勝利条件（元のテストではコメントアウトされていた全方向を網羅）
  win_condition = [
      [(0, 0), (0, 1), (0, 2)],  # 横3つ
      [(1, 0), (1, 1), (1, 2)],
      [(2, 0), (2, 1), (2, 2)],
      [(0, 0), (1, 0), (2, 0)],  # 縦3つ
      [(0, 1), (1, 1), (2, 1)],
      [(0, 2), (1, 2), (2, 2)],
      [(0, 0), (1, 1), (2, 2)],  # 斜め2つ
      [(0, 2), (1, 1), (2, 0)],
  ]

  def setup_method(self):
    self.g = CircleCrossGame(player_0='Tori', player_1='Ari')

  # 1. '○' 勝利判定テスト（全8パターン）
  def test_check_circle_all_patterns(self):
    for win_row in self.win_condition:
      mock_matrix = [['__'] * 3 for _ in range(3)]
      for a, b in win_row:
        mock_matrix[a][b] = self.mark[0]
      assert self.g.check(mock_matrix) == 'win ○さん'

  # 2. '☓' 勝利判定テスト（全8パターン）
  def test_check_cross_all_patterns(self):
    for win_row in self.win_condition:
      mock_matrix = [['__'] * 3 for _ in range(3)]
      for a, b in win_row:
        mock_matrix[a][b] = self.mark[1]
      assert self.g.check(mock_matrix) == 'win ☓さん'

  # 3. 引き分け判定テスト（元のテストケースを継承）
  def test_check_even(self):
    even_condition = [
        [(0, 0, 0), (0, 1, 1), (0, 2, 0)],  # ○ ☓ ○
        [(1, 0, 1), (1, 1, 0), (1, 2, 1)],  # ☓ ○ ☓
        [(2, 0, 1), (2, 1, 0), (2, 2, 1)],  # ☓ ○ ☓
    ]
    for even_row in even_condition:
      for c, d, e in even_row:
        self.g.matrix[c][d] = self.mark[e]
    assert self.g.check(self.g.matrix) == '引き分け'

  # 4. 重複入力（すでに置かれたマスへの入力）を拒否するテスト
  def test_duplicate_move_rejected(self):
    assert self.g.play_step(1, 2) is True  # 1手目は成功
    assert self.g.matrix[1][2] == '○'
    assert self.g.turn == 1  # 手番が '☓' に移っている

    assert self.g.play_step(1, 2) is False  # 同じマスへの2手目は失敗
    assert self.g.matrix[1][2] == '○'  # 上書きされていないこと
    assert self.g.turn == 1  # 手番が変わっていないこと

  # 5. Computerの思考ロジックテスト（王手阻止＆勝ち確定）
  def test_computer_blocks_player_win(self):
    # プレーヤー(○)が (0,0) と (0,1) に置いて王手をかけた状態
    matrix = [
        ['○', '○', '__'],
        ['__', '☓', '__'],
        ['__', '__', '__'],
    ]
    cpu = Computer(matrix)
    assert cpu.next_move() == (0, 2)  # 阻止のために (0, 2) を選ぶはず


class TestWebAndDatabase:
  """FlaskのWeb画面操作とSQLite保存の統合テスト"""

  def setup_method(self):
    app.config['TESTING'] = True
    self.client = app.test_client()

  def test_full_game_flow_and_db_save(self):
    # 1. 対人戦で新規ゲーム開始
    res = self.client.post(
        '/start', data={'mode': 'pvp', 'player_0': 'Tori', 'player_1': 'Ari'}
    )
    assert res.status_code == 302  # リダイレクト成功

    # 2. 交互に打って '○'(Tori) が横一列で勝利する手順
    self.client.post('/move/0/0')  # ○
    self.client.post('/move/1/0')  # ☓
    self.client.post('/move/0/1')  # ○
    self.client.post('/move/1/1')  # ☓
    self.client.post('/move/0/2')  # ○ 勝利！

    # 3. DBの直近履歴に 'Tori' の勝ち点3が保存されているか確認
    recent = db.get_recent_games(1)
    assert len(recent) >= 1
    assert recent[0].my_name == 'Tori'
    assert recent[0].my_name_score == 3
    assert recent[0].opponent == 'Ari'
    assert recent[0].opponent_score == 0
