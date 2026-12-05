[doc("Show the recipes")]
default:
    @just --list

# show recipe for example 'just show start'
show name:
    @just --show {{name}}


start-dev: docker-build-dev docker-up-dev
start-dev-no-cache: docker-build-dev-no-cache docker-up-dev

docker-build-dev:
    docker compose -f docker-compose-dev.yaml build

docker-up-dev:
    docker compose -f docker-compose-dev.yaml up

docker-build-dev-no-cache:
    docker compose -f docker-compose-dev.yaml build --no-cache


start-prod: docker-build-prod docker-up-prod
start-prod-no-cache: docker-build-prod-no-cache docker-up-prod

docker-build-prod:
    docker compose build

docker-up-prod:
    docker compose up

docker-build-prod-no-cache:
    docker compose build --no-cache

test:
    uv run pytest -s

#oneliner for checking linter format
format: ruff-check ruff-format

ruff-check:
    uv run ruff check .

ruff-check-autofix:
    uv run ruff check --fix .

ruff-format:
    uv run ruff format --check .

ruff-format-autofix:
    uv run ruff format .
