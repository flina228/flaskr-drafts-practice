"""Drafts module: publication states, list of drafts and publishing."""

from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db

DRAFT = "draft"
PUBLISHED = "published"
STATUSES = (DRAFT, PUBLISHED)

bp = Blueprint("drafts", __name__)


@bp.route("/drafts")
@login_required
def index():
    """Show the drafts of the current user, most recent first."""
    posts = (
        get_db()
        .execute(
            "SELECT id, title, body, created FROM post"
            " WHERE author_id = ? AND status = ?"
            " ORDER BY created DESC",
            (g.user["id"], DRAFT),
        )
        .fetchall()
    )
    return render_template("drafts/index.html", posts=posts)


@bp.route("/<int:id>/publish", methods=("POST",))
@login_required
def publish(id):
    """Publish a draft that belongs to the current user.

    :raise 404: if the current user has no draft with this id
    """
    db = get_db()
    cursor = db.execute(
        "UPDATE post SET status = ?"
        " WHERE id = ? AND author_id = ? AND status = ?",
        (PUBLISHED, id, g.user["id"], DRAFT),
    )

    if cursor.rowcount == 0:
        abort(404)

    db.commit()
    flash("Запись опубликована.")
    return redirect(url_for("index"))
