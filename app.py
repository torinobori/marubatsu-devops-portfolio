import db
from flask import Flask, redirect, render_template, request, url_for
from game import CircleCrossGame

app = Flask(__name__)
game_instance = CircleCrossGame()


@app.route("/", methods=["GET"])
def index():
  recent_games = db.get_recent_games(5)
  return render_template(
      "index.html", game=game_instance, recent_games=recent_games
  )


@app.route("/start", methods=["POST"])
def start():
  global game_instance
  mode = request.form.get("mode", "cpu")
  p0 = request.form.get("player_0", "").strip() or "あなた"

  if mode == "cpu":
    p1 = "Computer"
  else:
    p1_input = request.form.get("player_1", "").strip()
    # 元の仕様通り「Computer」や空白を防ぐ
    if not p1_input or p1_input == "Computer":
      p1 = "お友達"
    else:
      p1 = p1_input

  game_instance = CircleCrossGame(player_0=p0, player_1=p1)
  return redirect(url_for("index"))


@app.route("/move/<int:x>/<int:y>", methods=["POST"])
def move(x, y):
  if game_instance.result is None:
    game_instance.play_step(x, y)
    # 決着がついたらDBにスコアを保存
    if game_instance.result is not None:
      db.save_score(game_instance.result, game_instance.player)
  return redirect(url_for("index"))


if __name__ == "__main__":
  app.run(host="0.0.0.0", port=5000)

