.PHONY: fix check migrate run create-user create-token revoke-token

fix:
	uv run ruff format .
	uv run ruff check --fix .

check:
	uv run ruff check .
	uv run pyright

migrate:
	uv run alembic upgrade head

run:
	uv run offer-grind

# Temporary user/token provisioning helpers until OAuth/onboarding is added.
create-user:
	@test -n "$(NAME)" || (echo 'Usage: make create-user NAME="Your Name" [EMAIL="you@example.com"] [TOKEN_NAME="default"]' && exit 1)
	uv run python scripts/admin.py create-user --name "$(NAME)" $(if $(EMAIL),--email "$(EMAIL)",) $(if $(TOKEN_NAME),--token-name "$(TOKEN_NAME)",)

create-token:
	@test -n "$(USER_ID)" || (echo 'Usage: make create-token USER_ID="<uuid>" [TOKEN_NAME="default"]' && exit 1)
	uv run python scripts/admin.py create-token --user-id "$(USER_ID)" $(if $(TOKEN_NAME),--name "$(TOKEN_NAME)",)

revoke-token:
	@test -n "$(TOKEN_ID)" || (echo 'Usage: make revoke-token TOKEN_ID="<uuid>"' && exit 1)
	uv run python scripts/admin.py revoke-token --token-id "$(TOKEN_ID)"
