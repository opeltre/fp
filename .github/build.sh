# Helpers to build and test the fp package with uv.
# Source this file, then call `build "jax:torch"`, `run_linter`, ...

PYTHON_VERSION=3.11

function torchinstall () {
    case $1 in
        cpu)
            uv pip install torch --index-url https://download.pytorch.org/whl/cpu
            ;;
        [0-9|.]*)
            uv pip install "torch==$1" --index-url https://download.pytorch.org/whl/cpu
            ;;
    esac
}

function jaxinstall () {
    case $1 in
        cpu)
            uv pip install -U "jax[cpu]"
            ;;
        [0-9|.]*)
            uv pip install "jax==$1"
            ;;
    esac
}

function build() {
    echo "> Sync the uv environment (python $PYTHON_VERSION)"
    uv sync --python "$PYTHON_VERSION" --group dev --extra jax
    source .venv/bin/activate
    echo "..."
    if [[ $1 = *torch* ]]; then
        echo "> Install torch (cpu)"
        torchinstall cpu
        echo "..."
    fi
    if [[ $1 = *jax* ]]; then
        echo "> Install jax (cpu)"
        jaxinstall cpu
        echo "..."
    fi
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
