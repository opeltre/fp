# Helpers to build and test the fp package with uv.
# Source this file, then call `build "jax:torch"`, `run_linter`, ...

PYTHON_VERSION=3.11

function build() {
    echo "> Sync the uv environment (python $PYTHON_VERSION)"
    local extras=()
    if [[ $1 = *jax* ]]; then
        extras+=(--extra jax)
    fi
    if [[ $1 = *torch* ]]; then
        extras+=(--extra torch)
    fi
    uv sync --python "$PYTHON_VERSION" --group dev "${extras[@]}"
    source .venv/bin/activate
    echo "..."
}

function run_linter() {
    # exit-zero treats all errors as warnings. The GitHub editor is 127 chars wide
    # .venv/ must be excluded: uv creates the environment inside the repository
    uvx --from flake8 --with flake8-future-annotations flake8 . --exit-zero \
         --exclude=examples/,./.venv/ \
         --max-complexity=10 \
         --max-line-length=127 \
         --statistics \
         --count
}
