#!/usr/bin/env python3
"""정적 빌드에서 CSS를 포함한 파일 미리보기를 생성합니다."""

from pathlib import Path
import re


def export_previews(build_dir: Path, output_dir: Path) -> None:
    routes = {
        "/": ("index.html", "index.html"),
        "/projects/commerce-platform/": ("projects/commerce-platform/index.html", "commerce.html"),
        "/projects/shopping-assistant/": ("projects/shopping-assistant/index.html", "shopping-agent.html"),
        "/projects/agent-factory/": ("projects/agent-factory/index.html", "agent-factory.html"),
        "/404": ("404.html", "404.html"),
    }
    output_dir.mkdir(parents=True, exist_ok=True)

    def inline_styles(match: re.Match[str]) -> str:
        asset = (build_dir / match.group(1).lstrip("/")).resolve()
        if build_dir.resolve() not in asset.parents:
            raise ValueError("스타일 경로가 빌드 디렉터리를 벗어났습니다.")
        css = asset.read_text(encoding="utf-8").replace("</style", "<\\/style")
        return f"<style>{css}</style>"

    def local_link(match: re.Match[str]) -> str:
        original = match.group(1)
        path, separator, fragment = original.partition("#")
        if path in routes:
            target = routes[path][1]
            return f'href="{target}{separator}{fragment}"'
        return match.group(0)

    for source, destination in routes.values():
        html = (build_dir / source).read_text(encoding="utf-8")
        html = re.sub(
            r'<link\b(?=[^>]*\brel="stylesheet")[^>]*\bhref="([^"]+)"[^>]*>',
            inline_styles,
            html,
        )
        html = re.sub(r'href="([^"]*)"', local_link, html)
        (output_dir / destination).write_text(html, encoding="utf-8")
    print(f"파일 미리보기 {len(routes)}개 생성: {output_dir}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    artifact = root / "docs/artifact/portfolio-frame"
    export_previews(artifact / "build", artifact / "preview")
