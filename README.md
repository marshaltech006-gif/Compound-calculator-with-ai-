# Python virtual environment for this project

This workspace uses a local Python virtual environment named `.venv`.

Activation (PowerShell - recommended on Windows):

```powershell
# Activate the venv in PowerShell
. .venv\Scripts\Activate.ps1

# Install dependencies if any
pip install -r requirements.txt

# Run Python using the venv's interpreter
python -m pip list
```

Activation (Command Prompt):

```cmd
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

Activation (Git Bash / WSL / Bash):

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

Notes:
- The venv was created in the workspace root as `.venv`.
- To remove the virtual environment, simply delete the `.venv` directory.
- Add your project dependencies to `requirements.txt`.

If you wanted a different environment type (Conda, pipenv, or a Node/npm environment) tell me and I will recreate it.
