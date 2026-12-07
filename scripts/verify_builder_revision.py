"""Fail early on mixed MEGAsync community builder revisions.

The package/staging revision is the single source of truth; this read-only
validator does not download anything or edit the checkout.
"""
from __future__ import annotations
import argparse
from pathlib import Path
import re


def validate(root: Path) -> str:
    root = Path(root)
    def read(path: str) -> str:
        file = root / path
        if not file.is_file():
            raise RuntimeError(f'Builder revision preflight: missing {path}; extract the complete kit')
        return file.read_text(encoding='utf-8')

    stage = read('scripts/stage.py')
    match = re.search(r"(?m)^ROOT='MEGAsyncPortable'; REV='(b1r\d+)'$", stage)
    if match is None:
        raise RuntimeError('Builder revision preflight: scripts/stage.py has no recognized REV')
    rev = match.group(1)
    required = {
        'README.md': [f'Kit — {rev}'],
        '.github/workflows/build-portableapps.yml': [
            f'package-revision: {rev}',
            f'-{rev}-${{{{ env.UPSTREAM_SHA }}}}',
            f'MEGAsyncPortable-${{{{ env.APP_VERSION }}}}-{rev}-unpublished',
        ],
        '.github/workflows/refresh-icons-only.yml': [
            f'package-revision: {rev}',
            f'MEGA-launcher-only-{rev}-installer-failed',
            f'out/MEGAsyncPortable_*_{rev}_x64.zip',
            f'-{rev}-${{{{ env.UPSTREAM_SHA }}}}',
        ],
        '.github/workflows/packaging-only.yml': [
            f'default: {rev}',
        ],
        'scripts/detect_msvc_qt_compat.py': [f"REVISION = '{rev}'"],
        'scripts/ensure_winrt_link.py': [f"REV = '{rev}'"],
    }
    mismatches = []
    for filename, expected_fragments in required.items():
        content = read(filename)
        for fragment in expected_fragments:
            if fragment not in content:
                mismatches.append(f'{filename}: expected {fragment!r}')
    if mismatches:
        raise RuntimeError(
            f'Builder revision mismatch: staging is {rev}, but expected markers are missing:\n'
            + '\n'.join(' - ' + msg for msg in mismatches)
            + '\nExtract the entire builder kit at your repository root, including .github/workflows, and commit all modified files.'
        )
    return rev


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    options = parser.parse_args()
    print(f'STATIC-VALIDATED: consistent source-build, launcher-only, and packaging revision {validate(options.root)}')


if __name__ == '__main__':
    main()
