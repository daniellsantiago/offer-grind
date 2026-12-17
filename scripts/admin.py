import argparse
import json
import sys
from uuid import UUID

from offer_grind.config import load_settings
from offer_grind.database import create_database_engine, create_session_factory
from offer_grind.services.auth_service import AuthService


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="scripts/admin.py",
        description="Temporary script to manage offer-grind users and API tokens.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    create_user_parser = subparsers.add_parser(
        "create-user",
        help="Create a new user and issue an initial bearer token.",
    )
    create_user_parser.add_argument("--name", required=True, help="User display name.")
    create_user_parser.add_argument("--email", default=None, help="Optional email.")
    create_user_parser.add_argument(
        "--token-name",
        default="default",
        help="Label for the initial token (e.g. cursor-mac).",
    )

    create_token_parser = subparsers.add_parser(
        "create-token",
        help="Issue an additional bearer token for an existing user.",
    )
    create_token_parser.add_argument(
        "--user-id",
        required=True,
        type=UUID,
        help="Target user UUID.",
    )
    create_token_parser.add_argument(
        "--name",
        default="default",
        help="Label for the token.",
    )

    revoke_token_parser = subparsers.add_parser(
        "revoke-token",
        help="Revoke an API token by its UUID.",
    )
    revoke_token_parser.add_argument(
        "--token-id",
        required=True,
        type=UUID,
        help="Token UUID to revoke.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    settings = load_settings()
    engine = create_database_engine(settings)
    try:
        session_factory = create_session_factory(engine)
        auth_service = AuthService(session_factory)

        if args.command == "create-user":
            user, raw_token = auth_service.create_user(
                name=args.name,
                email=args.email,
                token_name=args.token_name,
            )
            mcp_snippet = json.dumps(
                {
                    "url": f"http://{settings.mcp_host}:{settings.mcp_port}/mcp",
                    "headers": {"Authorization": f"Bearer {raw_token}"},
                },
                indent=2,
            )
            print(f"User ID: {user.id}")
            print(f"Token (save now, shown once): {raw_token}")
            print("\nMCP client config snippet:")
            print(mcp_snippet)
            return 0

        if args.command == "create-token":
            raw_token = auth_service.create_token(
                user_id=args.user_id,
                name=args.name,
            )
            print(f"Token (save now, shown once): {raw_token}")
            return 0

        if args.command == "revoke-token":
            auth_service.revoke_token(token_id=args.token_id)
            print(f"Revoked token {args.token_id}")
            return 0
    finally:
        engine.dispose()

    return 1


if __name__ == "__main__":
    sys.exit(main())
