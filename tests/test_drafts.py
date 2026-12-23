import pytest

from flaskr.db import get_db


def create_draft(client, title="my draft"):
    return client.post(
        "/create", data={"title": title, "body": "text", "status": "draft"}
    )


def get_status(app, id):
    with app.app_context():
        row = get_db().execute("SELECT status FROM post WHERE id = ?", (id,))
        return row.fetchone()["status"]


def test_draft_is_saved_but_hidden_from_feed(app, client, auth):
    auth.login()
    response = create_draft(client)
    assert response.headers["Location"] == "/drafts"
    assert get_status(app, 2) == "draft"
    assert b"my draft" not in client.get("/").data
    assert b"my draft" in client.get("/drafts").data


def test_drafts_list_contains_only_own_drafts(client, auth):
    auth.login()
    create_draft(client)
    auth.logout()
    auth.login("other", "other")
    assert b"my draft" not in client.get("/drafts").data


def test_publish(app, client, auth):
    auth.login()
    create_draft(client)
    response = client.post("/2/publish")
    assert response.headers["Location"] == "/"
    assert get_status(app, 2) == "published"
    assert b"my draft" in client.get("/").data


def test_other_user_cannot_publish(app, client, auth):
    auth.login()
    create_draft(client)
    auth.logout()
    auth.login("other", "other")
    assert client.post("/2/publish").status_code == 404
    assert get_status(app, 2) == "draft"


@pytest.mark.parametrize(
    ("method", "path"), (("get", "/drafts"), ("post", "/1/publish"))
)
def test_login_required(client, method, path):
    response = getattr(client, method)(path)
    assert response.headers["Location"] == "/auth/login"


def test_published_post_is_public(client):
    assert b"test title" in client.get("/1").data


def test_upgrade_db_keeps_posts(app, runner):
    with app.app_context():
        get_db().execute("ALTER TABLE post DROP COLUMN status")
        assert "upgraded" in runner.invoke(args=["upgrade-db"]).output
        assert "up to date" in runner.invoke(args=["upgrade-db"]).output

    assert get_status(app, 1) == "published"


@pytest.mark.parametrize(
    ("method", "path"),
    (("get", "/2"), ("get", "/2/update"), ("post", "/2/delete")),
)
def test_foreign_draft_is_not_found(client, auth, method, path):
    auth.login()
    create_draft(client)
    auth.logout()
    auth.login("other", "other")
    assert getattr(client, method)(path).status_code == 404


def test_guest_cannot_read_draft(client, auth):
    auth.login()
    create_draft(client)
    assert client.get("/2").status_code == 200
    auth.logout()
    assert client.get("/2").status_code == 404


def test_editor_keeps_current_status(client, auth):
    auth.login()
    create_draft(client)
    response = client.get("/2/update")
    assert b'<option value="draft" selected>' in response.data


@pytest.mark.parametrize("path", ("/create", "/1/update"))
def test_unknown_status_is_rejected(app, client, auth, path):
    auth.login()
    data = {"title": "t", "body": "", "status": "abc"}
    response = client.post(path, data=data)
    assert response.status_code == 200
    assert b"Unknown status." in response.data
    assert get_status(app, 1) == "published"
