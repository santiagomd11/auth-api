from app.models import User


def test_create_user(db):
    user = User(username="alice", email="alice@example.com")
    user.set_password("secret123")
    db.session.add(user)
    db.session.commit()

    assert user.id is not None
    assert user.username == "alice"
    assert user.role == "user"


def test_password_hashing(db):
    user = User(username="bob", email="bob@example.com")
    user.set_password("mypassword")

    assert user.password_hash != "mypassword"
    assert user.check_password("mypassword") is True
    assert user.check_password("wrongpassword") is False


def test_user_to_dict(db):
    user = User(username="carol", email="carol@example.com", role="admin")
    user.set_password("pass")
    db.session.add(user)
    db.session.commit()

    d = user.to_dict()
    assert d["username"] == "carol"
    assert d["role"] == "admin"
    assert "password_hash" not in d


def test_default_role_is_user(db):
    user = User(username="dave", email="dave@example.com")
    user.set_password("pass")
    db.session.add(user)
    db.session.commit()

    assert user.role == "user"
    assert user.is_active is True
