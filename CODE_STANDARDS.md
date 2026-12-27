# Code standards

Based on the existing code. There is no linter or formatter config, so match the surrounding code.

## Python

- **Compatibility:** Python 3.9 or later, standard library only.
- **Structure:** scripts have a module docstring with usage and exit codes, small functions, and a `main()` that returns the exit code. Constants are `UPPER_CASE` at the top, compiled regular expressions included.
- **Naming:** full words in `snake_case`, classes in `PascalCase`. No single-letter names, except in short comprehensions and `i` for an index.
- **Formatting:** four spaces, double quotes, lines up to 100 characters, trailing commas in multi-line literals.
- **Files:** `pathlib.Path`, and `encoding="utf-8"` when reading or writing repository files.
- **Errors:** raise the script's own `Failure` for expected problems and catch it in `main()`. Print `error: …` to stderr. Never swallow an exception.
- **Typing:** no annotations. A docstring says what a function returns when the name does not.
- **Comments:** only for why, not what.

## Tests

- `unittest`, in `tests/test_<subject>.py`, run with `python3 -m unittest discover -s tests`.
- Test names state the behaviour: `test_version_lowered`. Use `subTest` when looping over cases.
- Scripts are tested by running them as a subprocess in a temporary folder, never against the real home directory.

## Prompts (`agents/`, `skills/`, `hooks/orchid.md`)

- Plain, short English. State each rule once, where the agent needs it.
- Agents share the same section order: role, "The crew", responsibilities, workflow, principles, final report.
- An agent's `description` starts with its name and role: `Solene, Solution Architect. Use when …`.
- No path that exists on one machine only.
