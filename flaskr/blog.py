from flask import Blueprint
from flask import flash
from flask import g
from flask import redirect
from flask import render_template
from flask import request
from flask import url_for
from werkzeug.exceptions import abort

from .auth import login_required
from .db import get_db
from .drafts import DRAFT
from .drafts import PUBLISHED
from .drafts import STATUSES

bp = Blueprint("blog", __name__)


@bp.route("/")
def index():
    """Show published posts, most recent first."""
    db = get_db()
    posts = db.execute(
        "SELECT p.id, title, body, created, author_id, username"
        " FROM post p JOIN user u ON p.author_id = u.id"
        " WHERE p.status = ?"
        " ORDER BY created DESC",
        (PUBLISHED,),

    ).fetchall()
    return render_template("blog/index.html", posts=posts)


def get_post(id, check_author=True):
    """Get a post and its author by id.

    Checks that the id exists and optionally that the current user is
    the author.

    :param id: id of post to get
    :param check_author: require the current user to be the author
    :return: the post with author information
    :raise 404: if a post with the given id doesn't exist
    :raise 403: if the current user isn't the author
    """
    post = (
        get_db()
        .execute(
            "SELECT p.id, title, body, created, author_id, username, status"
            " FROM post p JOIN user u ON p.author_id = u.id"
            " WHERE p.id = ?",
            (id,),
        )
        .fetchone()
    )

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    # a draft doesn't exist for anyone but its author
    is_author = g.user is not None and post["author_id"] == g.user["id"]

    if post["status"] == DRAFT and not is_author:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post["author_id"] != g.user["id"]:
        abort(403)

    return post

def redirect_after_save(status):
    """Send the author to the list that contains the saved post."""
    if status == DRAFT:
        return redirect(url_for("drafts.index"))

    return redirect(url_for("blog.index"))

@bp.route("/create", methods=("GET", "POST"))
@login_required
def create():
    """Create a new post for the current user."""
    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        status = request.form.get("status", PUBLISHED)
        error = None

        if not title:
            error = "Title is required."
        elif status not in STATUSES:
            error = "Unknown status."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "INSERT INTO post (title, body, author_id, status)"
                " VALUES (?, ?, ?, ?)",
                (title, body, g.user["id"], status),
            )
            db.commit()
            return redirect_after_save(status)

    return render_template("blog/create.html")


@bp.route("/<int:id>")
def detail(id):
    """Show a single post by its direct link."""
    post = get_post(id, check_author=False)
    return render_template("blog/detail.html", post=post)


@bp.route("/<int:id>/update", methods=("GET", "POST"))
@login_required
def update(id):
    """Update a post if the current user is the author."""
    post = get_post(id)

    if request.method == "POST":
        title = request.form["title"]
        body = request.form["body"]
        status = request.form.get("status", post["status"])
        error = None

        if not title:
            error = "Title is required."
        elif status not in STATUSES:
            error = "Unknown status."

        if error is not None:
            flash(error)
        else:
            db = get_db()
            db.execute(
                "UPDATE post SET title = ?, body = ?, status = ? WHERE id = ?",
                (title, body, status, id),
            )
            db.commit()
            return redirect_after_save(status)

    return render_template("blog/update.html", post=post)


@bp.route("/<int:id>/delete", methods=("POST",))
@login_required
def delete(id):
    """Delete a post.

    Ensures that the post exists and that the logged in user is the
    author of the post.
    """
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))
