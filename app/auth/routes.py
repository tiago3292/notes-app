import re
from flask import Blueprint, render_template, url_for, request, redirect, flash
from flask_login import login_user, login_required, current_user, logout_user
from sqlalchemy.exc import IntegrityError
from werkzeug.security import generate_password_hash, check_password_hash
from urllib.parse import urlparse
from ..models import User #"go back to app/ then into models"
from .. import db, login_manager

auth_bp = Blueprint('auth', __name__, template_folder='../templates/auth')

def _is_safe_local_path(target: str) -> bool:
		if not target:
			return False
		parts = urlparse(target)
		return parts.scheme == "" and parts.netloc == "" and target.startswith("/")

@login_manager.user_loader #stub
def load_user(user_id):
	return User.query.get(int(user_id))

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
	errors = []

	if request.method == "POST":
		username = (request.form.get("username") or "").strip()
		email = (request.form.get("email") or "").strip()
		password = request.form.get("password") or ""
		confirm = request.form.get("confirm_password") or ""

		if not (3 <= len(username) <= 80):
			errors.append("Username must be between 3 and 80 characters")

		if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
			errors.append("Please enter a valid email address")

		if len(password) < 6:
			errors.append("Password must be at least 6 characters")

		if password != confirm:
			errors.append("Passwords don't match")

		if not errors:

			try:
				pw_hash = generate_password_hash(password)
				user = User(username=username, email=email, password_hash=pw_hash)
				db.session.add(user)
				db.session.commit()

				flash("Account created successfully. Please login", "success")
				return redirect(url_for('auth.login'))

			except IntegrityError:
				db.session.rollback()
				errors.append("Username or email already registered")

	return render_template("register.html", errors=errors)

@auth_bp.route("/login", methods=["GET", "POST"])
def login():

	errors = []

	if request.method == "POST":
		email = (request.form.get("email") or "").strip()
		password = request.form.get("password") or ""

		if not email:
			errors.append("Email is required")

		if not password:
			errors.append("Password is required")

		if not errors:
			user = User.query.filter_by(email=email).first()

			if not user or not check_password_hash(user.password_hash, password):
				errors.append("Invalid email or password")

			else:
				remember_flag = request.form.get("remember") == "1"

				login_user(user)

				next_url = request.form.get("next") or request.args.get("next") or ""
				if _is_safe_local_path(next_url):
					return redirect(next_url)
				return redirect(url_for("dashboard"))

	return render_template("login.html", errors=errors)

@auth_bp.route("/logout")
def logout():
	logout_user()
	flash("You have been logged out", "success")
	return redirect(url_for("index"))

@auth_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
	errors = []

	if request.method == "POST":
		current_pw = request.form.get("current_password") or ""
		new_pw = request.form.get("new_password") or ""
		confirm_pw = request.form.get("confirm_password") or ""

		if not check_password_hash(current_user.password_hash, current_pw):
			errors.append("Current password id incorrect")

		if len(new_pw) < 6:
			errors.append("New password must have at least 6 characters")

		if new_pw != confirm_pw:
			errors.append("New password and confirmation do not match")

		if not errors:
			current_user.password_hash = generate_password_hash(new_pw)
			db.session.commit()

			flash("Your passwordhas been updated", "success")
			return redirect(url_for("dashboard"))

	return render_template("change_password.html", errors=errors)