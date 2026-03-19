from flask import Blueprint, render_template, url_for, request, redirect, flash
from flask_login import login_required

notes_bp = Blueprint("notes", __name__, template_folder="../templates/notes")

@notes_bp.route("/notes")
@login_required
def notes():
	return render_template("notes.html")

@notes_bp.route("/notes/new", methods=["GET", "POST"])
@login_required
def new_note():

	error = []
	
	if request.method == "POST":

		title = request.form.get("title")
		text = request.form.get("text")

		if not title or "title" not in title:
			error.append("Title is required")

		return url_for("notes")

	return render_template("newnote.html", error=error)