"""Disposable inputs for integration tests whose scripts write under their own root."""
from contextlib import contextmanager
from pathlib import Path
import shutil
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def ignore(directory, names):
    skipped = {"__pycache__", "reference_inputs", ".git"}
    for name in set(names) - skipped:
        path = Path(directory) / name
        if path.is_symlink():
            raise ValueError(f"Refusing a linked fixture input: {path}")
    return skipped


@contextmanager
def isolated_repo():
    # The renderer resolves paths from __file__, not just cwd. The workflow
    # audit also needs the evidence from both example projects.
    with tempfile.TemporaryDirectory(prefix="tourisme-") as directory:
        repo = Path(directory)
        for name in ("README.md", "SKILL.md", "scripts", "skills", "templates",
                     "reader_profiles", "docs", "examples/sri_lanka_pre_1948",
                     "examples/sri_lanka_post_1948"):
            source = ROOT / name
            if source.resolve() != source or source in repo.resolve().parents:
                raise ValueError(f"Unsafe fixture input: {source}")
            if source.is_dir():
                shutil.copytree(source, repo / name, ignore=ignore)
            else:
                shutil.copyfile(source, repo / name)
        yield repo
