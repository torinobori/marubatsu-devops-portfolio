import os
import sqlalchemy
import sqlalchemy.orm

# dataフォルダがなければ自動作成する
os.makedirs('data', exist_ok=True)

Base = sqlalchemy.orm.declarative_base()


class Person(Base):
  __tablename__ = 'persons'
  id = sqlalchemy.Column(
      sqlalchemy.Integer, primary_key=True, autoincrement=True
  )
  my_name = sqlalchemy.Column(sqlalchemy.String(14))
  my_name_score = sqlalchemy.Column(sqlalchemy.Integer)
  opponent = sqlalchemy.Column(sqlalchemy.String(14))
  opponent_score = sqlalchemy.Column(sqlalchemy.Integer)


# 保存先を data/circle_cross_game.db に変更
engine = sqlalchemy.create_engine('sqlite:///data/circle_cross_game.db')
Base.metadata.create_all(engine)
Session = sqlalchemy.orm.sessionmaker(bind=engine)


def save_score(result: str, player: list):
  """対戦結果を勝ち点（勝3・分1・負0）に変換してDBに保存"""
  if result == 'win ○さん':
    my_name_score, opponent_score = 3, 0
  elif result == 'win ☓さん':
    my_name_score, opponent_score = 0, 3
  else:
    my_name_score, opponent_score = 1, 1

  session = Session()
  try:
    person = Person(
        my_name=player[0],
        my_name_score=my_name_score,
        opponent=player[1],
        opponent_score=opponent_score,
    )
    session.add(person)
    session.commit()
  finally:
    session.close()


def get_recent_games(limit: int = 5):
  """直近の対戦結果を新しい順に取得"""
  session = Session()
  try:
    return session.query(Person).order_by(Person.id.desc()).limit(limit).all()
  finally:
    session.close()

