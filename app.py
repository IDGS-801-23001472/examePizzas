from flask import Flask, render_template, request, redirect, url_for
from flask import flash
from flask import g
from pizzas.routes import pizzas

from config import DevelopmentConfig
from models import db
from flask_migrate import Migrate

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)
app.register_blueprint(pizzas)
db.init_app(app)
migrate = Migrate(app,db)


@app.route("/")
@app.route("/index")
def index():
    return redirect(url_for("pizzas.listado"))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run()