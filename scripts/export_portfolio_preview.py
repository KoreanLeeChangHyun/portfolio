#!/usr/bin/env python3
"""정적 빌드에서 CSS를 포함한 파일 미리보기를 생성합니다."""

from pathlib import Path
import re
import shutil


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

    def local_link(match: re.Match[str], theme: str | None) -> str:
        original = match.group(1)
        path, separator, fragment = original.partition("#")
        if path in routes:
            target = routes[path][1]
            if theme:
                target = target.removesuffix(".html") + f"-{theme}.html"
            return f'href="{target}{separator}{fragment}"'
        return match.group(0)

    for source, destination in routes.values():
        html = (build_dir / source).read_text(encoding="utf-8")
        html = re.sub(
            r'<link\b(?=[^>]*\brel="stylesheet")[^>]*\bhref="([^"]+)"[^>]*>',
            inline_styles,
            html,
        )
        for theme in (None, "blue", "teal", "coral", "monochrome"):
            preview = re.sub(r'href="([^"]*)"', lambda match: local_link(match, theme), html)
            filename = destination
            if theme:
                preview = preview.replace('data-theme="blue"', f'data-theme="{theme}"')
                filename = destination.removesuffix(".html") + f"-{theme}.html"
            (output_dir / filename).write_text(preview, encoding="utf-8")

    cards = []
    themes = [
        ("blue", "블루", "#3297F7", "기본 적용", "첨부 이미지의 차콜·블루·화이트"),
        ("teal", "청록", "#5EEAD4", "비교안", "차분한 배경에 선명한 포인트"),
        ("coral", "코랄", "#FF956D", "비교안", "따뜻한 인상을 주는 포인트"),
        ("monochrome", "무채색", "#D7DDE5", "비교안", "회색의 밝기 차이로 만드는 강조"),
    ]
    for theme, label, color, status, note in themes:
        screenshot = f"theme-{theme}.png"
        screenshot_source = output_dir.parent / screenshot
        if screenshot_source.is_file():
            shutil.copy2(screenshot_source, output_dir / screenshot)
        thumbnail = (
            f'<img src="{screenshot}" alt="{label} 테마의 포트폴리오 화면" loading="lazy">'
            if screenshot_source.is_file()
            else f'<div class="swatch" style="background:{color}" aria-hidden="true"></div>'
        )
        cards.append(f'<article><a class="thumbnail" href="index-{theme}.html">{thumbnail}</a>'
                     f'<div class="copy"><p class="status">{status}</p><h2>{label} <code>{color}</code></h2>'
                     f'<p>{note}</p><a class="open" href="index-{theme}.html">화면 열기</a></div></article>')
    comparison = '''<!doctype html><html lang="ko"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>포트폴리오 테마 비교</title>
<style>body{margin:0;background:#191a1b;color:#f5f6f7;font-family:system-ui,sans-serif;line-height:1.7}
*{box-sizing:border-box}main{max-width:1400px;margin:auto;padding:48px 28px}h1{font-size:30px;margin:0 0 12px}
p{color:#a7aeba}a{color:inherit;text-decoration:none}a:focus-visible{outline:2px solid #f2f3f5;outline-offset:4px}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px;margin-top:32px}
article{background:#13161d;border:1px solid #292e39;border-radius:10px;overflow:hidden}
.thumbnail{display:block;border-bottom:1px solid #292e39}img{width:100%;height:auto;display:block}
.swatch{height:140px}.copy{padding:22px}h2{margin:8px 0;font-size:22px}code{font-size:12px;color:#a7aeba}
.status{font-size:11px;margin:0}.open{display:inline-block;padding:8px 12px;border:1px solid #292e39;border-radius:6px;font-size:13px}
@media(max-width:800px){.grid{grid-template-columns:1fr}main{padding:28px 20px}}
</style></head><body><main><h1>포트폴리오 테마 비교</h1><p>같은 화면에서 포인트 색을 비교합니다. 기본 적용은 블루입니다.</p>
<div class="grid">''' + "".join(cards) + '''</div><p><a href="index.html">기본 포트폴리오 열기</a></p></main></body></html>'''
    (output_dir / "themes.html").write_text(comparison, encoding="utf-8")
    print(f"파일 미리보기 {len(routes) * (len(themes) + 1)}개와 테마 비교 생성: {output_dir}")


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent
    artifact = root / "docs/artifact/portfolio-frame"
    export_previews(artifact / "build", artifact / "preview")
