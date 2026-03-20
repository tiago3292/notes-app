from flask import Blueprint, render_template, url_for, request, redirect, flash
from flask_login import login_required
from ..models import Note
from .. import db

notes_bp = Blueprint("notes", __name__, template_folder="../templates/notes")

@notes_bp.route("/notes/new", methods=["GET", "POST"])
@login_required
def new_note():

	error = []
	
	if request.method == "POST":

		title = request.form.get("title")
		text = request.form.get("text")

		if not title or "title" not in title:
			error.append("Title is required")

		note = Note(title=title, text=text)
		db.session.add(note)
		db.session.commit()

		return redirect(url_for("dashboard"))

	return render_template("newnote.html", error=error)