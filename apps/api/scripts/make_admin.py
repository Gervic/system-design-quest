"""Grant or revoke the editorial/admin role: `python scripts/make_admin.py user@example.com [--revoke]`.

The role can only be changed here (or directly in the database), never through the public API."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.models import User  # noqa: E402
from app.database.session import SessionLocal  # noqa: E402


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        print("usage: make_admin.py EMAIL [--revoke]")
        return 2
    db = SessionLocal()
    try:
        user = db.query(User).filter_by(email=args[0]).first()
        if user is None:
            print("No user with that e-mail")
            return 1
        user.is_admin = "--revoke" not in argv
        db.commit()
        print(f"{'Granted' if user.is_admin else 'Revoked'} admin role")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
