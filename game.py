class Computer(object):
  mark = {0: '○', 1: '☓'}
  win_condition = [
      [(0, 0), (0, 1), (0, 2)],
      [(1, 0), (1, 1), (1, 2)],
      [(2, 0), (2, 1), (2, 2)],
      [(0, 0), (1, 0), (2, 0)],
      [(0, 1), (1, 1), (2, 1)],
      [(0, 2), (1, 2), (2, 2)],
      [(0, 0), (1, 1), (2, 2)],
      [(0, 2), (1, 1), (2, 0)],
  ]

  def __init__(self, matrix):
    self.matrix = matrix

  def next_move(self):
    # 1. Computerが王手なら勝ちに行く
    for win_row in self.win_condition:
      marks = [self.matrix[a][b] for a, b in win_row]
      if marks.count(self.mark[1]) == 2 and marks.count('__') == 1:
        for a, b in win_row:
          if self.matrix[a][b] == '__':
            return a, b

    # 2. プレーヤーが王手なら阻止する
    for win_row in self.win_condition:
      marks = [self.matrix[a][b] for a, b in win_row]
      if marks.count(self.mark[0]) == 2 and marks.count('__') == 1:
        for a, b in win_row:
          if self.matrix[a][b] == '__':
            return a, b

    # 3. 王手以外の優先順位（元のアルゴリズムを維持）
    if self.matrix[1][1] == '__':
      return 1, 1
    elif self.matrix[1][2] == self.mark[0] and self.matrix[2][2] == '__':
      return 2, 2
    elif self.matrix[2][1] == self.mark[0] and self.matrix[2][2] == '__':
      return 2, 2

    priority_cells = [
        (0, 0),
        (0, 2),
        (2, 2),
        (2, 0),
        (0, 1),
        (1, 2),
        (2, 1),
        (1, 0),
    ]
    for r, c in priority_cells:
      if self.matrix[r][c] == '__':
        return r, c


class CircleCrossGame(object):

  def __init__(self, player_0='あなた', player_1='Computer'):
    self.matrix = [['__'] * 3 for _ in range(3)]
    self.mark = {0: '○', 1: '☓'}
    self.player = [player_0, player_1]
    self.turn = 0  # 0: ○, 1: ☓
    self.result = None

  def check(self, matrix):
    win_condition = [
        [(0, 0), (0, 1), (0, 2)],
        [(1, 0), (1, 1), (1, 2)],
        [(2, 0), (2, 1), (2, 2)],
        [(0, 0), (1, 0), (2, 0)],
        [(0, 1), (1, 1), (2, 1)],
        [(0, 2), (1, 2), (2, 2)],
        [(0, 0), (1, 1), (2, 2)],
        [(0, 2), (1, 1), (2, 0)],
    ]
    for win_row in win_condition:
      win_count_0 = sum(1 for a, b in win_row if matrix[a][b] == self.mark[0])
      win_count_1 = sum(1 for a, b in win_row if matrix[a][b] == self.mark[1])
      if win_count_0 == 3:
        return 'win ○さん'
      elif win_count_1 == 3:
        return 'win ☓さん'

    # 8方向すべて揃っていない場合のみ引き分け判定
    total_count = sum(row.count(self.mark[0]) + row.count(self.mark[1]) for row in matrix)
    if total_count == 9:
      return '引き分け'
    return None

  def play_step(self, x: int, y: int):
    """Web画面から1手進めるメソッド"""
    if self.result is not None or self.matrix[x][y] != '__':
      return False

    # 現在の手番のマークを配置
    self.matrix[x][y] = self.mark[self.turn]
    self.result = self.check(self.matrix)

    if self.result:
      return True

    # 手番交代
    self.turn = 1 - self.turn

    # 次の相手がComputerなら自動で1手打つ
    if self.turn == 1 and self.player[1] == 'Computer':
      cx, cy = Computer(self.matrix).next_move()
      self.matrix[cx][cy] = self.mark[1]
      self.result = self.check(self.matrix)
      if not self.result:
        self.turn = 0

    return True

