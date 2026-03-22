from flask_login import UserMixin
from sqlalchemy import ForeignKey
from . import db

class User(UserMixin, db.Model):
	id = db.Column(db.Integer, primary_key=True)
	username = db.Column(db.String(80), unique=True, nullable=False)
	email = db.Column(db.String(120), unique=True, nullable=False)
	password_hash = db.Column(db.String(255), nullable=False)
	notes = db.relationship("Note", backref="author", lazy=True)

	def __repr__(self):
		return f"<User {self.username}>"

class Note(db.Model):
	id = db.Column(db.Integer, primary_key=True)
	title = db.Column(db.String(), nullable=False)
	text = db.Column(db.String())
	user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

	def __repr__(self):
		return f"<Note {self.title}>"