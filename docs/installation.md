# Install click2cwl

Use Python 3.10 or later. In your project's Python environment, run:

```console
python -m pip install click2cwl
```

For an isolated environment on Linux or macOS:

```console
python -m venv .venv
. .venv/bin/activate
python -m pip install click2cwl
```

On Windows, activate the environment with `.venv\Scripts\activate` in Command
Prompt instead.

Verify the installation:

```console
python -c "from click2cwl import dump; print('click2cwl is ready')"
```

## Use a Conda environment

Declare pip explicitly and install click2cwl through it:

```yaml
name: my_app
channels:
  - conda-forge
dependencies:
  - python>=3.10
  - pip
  - pip:
      - click2cwl
```

Save this as `environment.yml`, then run:

```console
conda env create -f environment.yml
conda activate my_app
```

Continue with the [first-export tutorial](gettingstarted.md), or
[integrate an existing command](how-to.md).
