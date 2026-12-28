# How the global installation finds its settings

The editable uv installation connects a user-wide `coding-tutor` command to the source checkout. This gives you two useful locations. The checkout holds the application and its `.env` file. Your current working directory holds whichever course or exercise you want to work on today.

## Check which location matters

| Item | How the tutor finds it |
| --- | --- |
| Program | PowerShell resolves `coding-tutor` from PATH. Run `Get-Command coding-tutor` to see the executable. |
| API key | A nonempty `OPENAI_API_KEY` in the process environment takes priority. Otherwise the CLI reads that key from the `.env` beside the checkout’s `pyproject.toml`. |
| Command settings | Only `--config-file FILE` loads a [TOML configuration file](USER_GUIDE.md#configuration-files). |
| Input and output files | Relative paths typed in the shell start in the current folder. Paths in TOML start in the configuration file's folder. |
| Model and store | Explicit `--model` and `--store` values take priority over TOML settings, followed by the shell variables `CODING_TUTOR_MODEL` and `CODING_TUTOR_STORE`. The built-in model is `gpt-5.4-mini`. File search is enabled when a store is selected. |

For example, if you launch a lesson in a course folder, `-o monday.md` creates the file there. You can start a second course elsewhere using the same checkout and credentials. The CLI reads only the API key from the project’s `.env`. Set any model or store defaults you want for a PowerShell session in that shell.

## Check an installation from a fresh shell

From the checkout, use `uv tool install --editable .` with Python 3.12 or later available. Keep the checkout at that location. If you move it or update its dependencies, run `uv tool install --reinstall --editable .` from the checkout’s new or current location.

Open PowerShell in a course folder to check the current location, the executable, and its help output.

```powershell
Get-Location
Get-Command coding-tutor
coding-tutor --help
```

Help verifies command discovery locally. To verify authenticated generation, ask for a short lesson. The following request selects its model for this invocation.

```powershell
coding-tutor lesson "Give me a five-minute lesson on Python loops" --model gpt-5.4-mini
```

If the shell uses an old key, remove its override with `Remove-Item Env:OPENAI_API_KEY -ErrorAction SilentlyContinue`. The next invocation then reads the project file. You can test whether a shell override exists with `[bool]$env:OPENAI_API_KEY` without displaying its value. [Setup in the user guide](USER_GUIDE.md#setup-and-first-lesson)
