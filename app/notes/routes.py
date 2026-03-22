from flask import Blueprint, render_template, url_for, request, redirect, flash
from flask_login import login_required, current_user
from sqlalchemy import select
from ..models import Note
from .. import db

notes_bp = Blueprint("notes", __name__, template_folder="../templates/notes")

@notes_bp.route("/notes/<int:id>")
@login_required
def note(id):
	note = Note.query.get(id)
	return render_template("note.html", note=note)


@notes_bp.route("/notes/new", methods=["GET", "POST"])
@login_required
def new_note():
	
	if request.method == "POST":

		title = request.form.get("title")
		text = request.form.get("text")

		if not title or not title.strip():
			flash("Title is required", "error")
		else:
			note = Note(title=title, text=text, author=current_user)
			db.session.add(note)
			db.session.commit()

			return redirect(url_for("dashboard"))

	return render_template("newnote.html")

@notes_bp.route("/notes/<int:id>/edit", methods=["GET", "POST"])
@login_required
def edit_note(id):

	note = Note.query.get_or_404(id)

	if note.user_id != current_user.id:
		abort(403)

	if request.method == "POST":
		new_title = request.form.get("title")
		new_text = request.form.get("text")

		if not new_title or not new_title.strip():
			flash("Title is required", "error")
		else:
			note.title = new_title
			note.text = new_text
			db.session.commit()
			return redirect(url_for("dashboard"))

	return render_template("editnote.html", note=note)

@notes_bp.post("/notes/<int:id>/delete")
@login_required
def delete_note(id):
	note = Note.query.get_or_404(id)

	if note.user_id != current_user.id:
		abort(403)

	db.session.delete(note)
	db.session.commit()
	flash("Note deleted successfully", "success")
	return(redirect(url_for("dashboard")))