from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_required
from sqlalchemy import text, create_engine
from datetime import timedelta

db = SQLAlchemy()
login_manager = LoginManager()

def create_app(): #Application factory patten
	app = Flask(__name__)

	app.config['SECRET_KEY'] = 'secret-key'
	app.config['SQLALCHEMY_DATABASE_URI'] = "postgresql://postgres:pwd@localhost:5432/app"
	app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
	app.config['REMEMBER_COOKIE_DURATION'] = timedelta(days=15)

	db.init_app(app)
	login_manager.init_app(app)
	login_manager.login_view = "auth.login"

	from .auth.routes import auth_bp
	from .notes.routes import notes_bp
	app.register_blueprint(auth_bp)
	app.register_blueprint(notes_bp)

	@app.route("/health/db")
	def health_db():
		try:
			db.session.execute(text("SELECT 1"))
			return {"db": "ok"}, 200
		except Exception as e:
			return {"db": "error", "detail": str(e)}, 500

	@app.route("/")
	def index():
		return render_template("index.html")

	@app.route("/dashboard")
	@login_required
	def dashboard():
		return render_template("dashboard.html")

	with app.app_context():
		db.create_all()

	return app