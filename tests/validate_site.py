from __future__ import annotations

from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REQUIRED_FILES = [
    ROOT / "index.html",
    ROOT / "privacy.html",
    ROOT / "privacy-release.html",
    ROOT / "terms.html",
    ROOT / "style.css",
    ROOT / ".nojekyll",
]
DEV_SITE_HTML_FILES = [ROOT / "index.html", ROOT / "privacy.html", ROOT / "terms.html"]
ALL_HTML_FILES = [*DEV_SITE_HTML_FILES, ROOT / "privacy-release.html"]
NAV_TARGETS = ["index.html", "privacy.html", "terms.html"]
RELEASE_PRIVACY_FORBIDDEN = [
    "Google Drive",
    "drive.file",
    "OAuth",
    "Google Picker",
    "診断ログ",
    "INTERNET",
    "RECORD_AUDIO",
    "記録管理",
    "kaynos.gm@gmail.com",
    'href="index.html"',
    'href="privacy.html"',
    'href="terms.html"',
]


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def require_text(path: Path, *needles: str) -> str:
    text = path.read_text(encoding="utf-8")
    for needle in needles:
        if needle not in text:
            fail(f"{path.name} is missing required text: {needle}")
    return text


def forbid_text(path: Path, *needles: str) -> None:
    text = path.read_text(encoding="utf-8")
    for needle in needles:
        if needle in text:
            fail(f"{path.name} contains forbidden text: {needle}")


def validate() -> None:
    for path in REQUIRED_FILES:
        if not path.exists():
            fail(f"missing required file: {path.relative_to(ROOT)}")

    for path in ALL_HTML_FILES:
        text = require_text(path, '<html lang="ja">', 'href="style.css"')
        if re.search(r'(?:href|src)="/', text):
            fail(f"{path.name} contains a root-absolute URL that can break GitHub Pages project paths")

    for path in DEV_SITE_HTML_FILES:
        text = path.read_text(encoding="utf-8")
        for target in NAV_TARGETS:
            if f'href="{target}"' not in text:
                fail(f"{path.name} is missing navigation link to {target}")

    require_text(
        ROOT / "index.html",
        "ClimbClip",
        "Google Drive",
        "プライバシーポリシー",
        "利用規約",
        "kaynos.gm@gmail.com",
    )
    require_text(
        ROOT / "privacy.html",
        "Google Drive",
        "drive.file",
        "kaynos.gm@gmail.com",
        "アクセス権の撤回",
    )
    require_text(
        ROOT / "terms.html",
        "禁止事項",
        "免責",
        "日本法",
        "kaynos.gm@gmail.com",
    )
    require_text(
        ROOT / "privacy-release.html",
        "ClimbClip",
        "プライバシーポリシー",
        "カメラ権限",
        "利用目的",
        "情報の保存および削除",
        "第三者提供",
        "kaynos.develop@gmail.com",
        "mailto:kaynos.develop@gmail.com",
    )
    forbid_text(ROOT / "privacy-release.html", *RELEASE_PRIVACY_FORBIDDEN)

    print("All site validation checks passed.")


if __name__ == "__main__":
    try:
        validate()
    except (OSError, UnicodeError) as exc:
        print(f"FAIL: {exc}")
        sys.exit(1)
