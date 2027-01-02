default:
    just --list

dev:
    docker compose -f compose-dev.yaml up -d

dev-down:
    docker compose -f compose-dev.yaml down

lint: lint-back lint-front

[working-directory('backend')]
lint-back:
    uv run ruff check --fix || true
    uv run ruff format
    uv run ty check

[working-directory('frontend')]
lint-front:
    bun run lint
    bun run format
    bun run type-check

tests: tests-back

[working-directory('backend')]
tests-back *options="":
    uv run pytest {{ options }}
