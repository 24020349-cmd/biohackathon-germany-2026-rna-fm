"""Checks newly contributed dataset recipes and builds them.

CI runs this on every pull request with WP1 label:

- see shared/check_structure.py (without model checks)
- see shared/build.py

Run it from the repository root:

    uv run python -m shared.build_on_pull
"""

from shared.check_structure import *

def repo_files():
    """The files git finds new, relative to the repository main."""
    listing = subprocess.run(
        ["git", "diff", "-z" ,"--name-only", "origin/main...HEAD"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout
    return [Path(p) for p in listing.split("\0") if p and (ROOT / p).is_file()]

def main():
    files = repo_files()
    errors = []
    check_files(files, errors)

    datasets = contributions("datasets", files)

    entries = {}
    for name in datasets:
        entry = check_dataset(name, files, errors)
        if entry is not None:
            entries[Path("datasets") / name / "dataset.json"] = entry
    check_metadata(entries, errors)

    for name in datasets:
        result = subprocess.run(
            ["uv", "run", "python", "-m", "shared.build", name],
            cwd=ROOT, check=False
        )
        exit_code: int = result.returncode
        if exit_code == 0:
            print(f"Checked {name} dataset: no problem")
        else:
            errors.append((Path("datasets") / name, None, 'build failed'))

    # Sorted by file, and once each: one schema error can come from two rules.
    errors = sorted(set(errors), key=lambda e: (str(e[0]), e[1] or 0, e[2]))
    for path, line, message in errors:
        print(f"{path}{f':{line}' if line else ''}: {message}")
        if os.environ.get("GITHUB_ACTIONS") == "true":
            print(f"::error file={path}{f',line={line}' if line else ''}::{message}")
    if errors:
        sys.exit(f"{len(errors)} problem(s) found")
    print(f"Checked {len(datasets)} dataset(s): no problems")


if __name__ == "__main__":
    main()
