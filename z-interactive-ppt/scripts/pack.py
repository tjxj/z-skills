#!/usr/bin/env python3
"""把演示源文件中的播放工具标记和显式列出的媒体放进单个 HTML。"""
import argparse
import base64
import os
from pathlib import Path
import re
import sys

STAGE = Path(__file__).resolve().parents[1] / "assets" / "stage.js"
MARK = "<!-- z-stage -->"
MEDIA = re.compile(r"\{\{asset:([^{}]+)\}\}")
MIME = {
    "jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png",
    "webp": "image/webp", "avif": "image/avif", "gif": "image/gif",
    "mp3": "audio/mpeg", "wav": "audio/wav", "m4a": "audio/mp4",
    "ogg": "audio/ogg", "mp4": "video/mp4", "webm": "video/webm",
    "woff": "font/woff", "woff2": "font/woff2",
}


def build(source, output, overwrite=False):
    source = source.resolve(strict=True)
    if source.suffix.lower() not in (".html", ".htm") or output.suffix.lower() != ".html":
        raise ValueError("输入和输出需为 HTML，成品用 .html 扩展名")
    if output.is_symlink() or source == output.resolve():
        raise ValueError("输出必须是独立文件，不能覆盖源稿或符号链接")
    if output.exists() and not overwrite:
        raise ValueError("输出已存在，请用新文件名，或确认后用 --replace")
    html = source.read_text(encoding="utf-8-sig")
    if html.count(MARK) > 1:
        raise ValueError("仅需在第一段演示代码前放一次播放工具标记")
    if MARK in html:
        html = html.replace(MARK, "<script>\n" + STAGE.read_text(encoding="utf-8") + "\n</script>")
    root = source.parent
    used = set()

    def media(match):
        name = match.group(1).strip()
        rel = Path(name)
        if rel.is_absolute() or any(part.startswith(".") for part in rel.parts):
            raise ValueError(f"资源须位于源稿目录内，且不能使用隐藏路径：{name}")
        resource = (root / rel).resolve(strict=True)
        if root not in resource.parents or resource != root / rel or not resource.is_file():
            raise ValueError(f"无效资源或符号链接：{name}")
        ext = resource.suffix.lower()[1:]
        if ext not in MIME:
            raise ValueError(f"不支持此媒体类型：{name}")
        used.add(resource)
        return "data:" + MIME[ext] + ";base64," + base64.b64encode(resource.read_bytes()).decode("ascii")

    html = MEDIA.sub(media, html)
    if "{{asset:" in html:
        raise ValueError("存在未填好的资源标记")
    output.parent.mkdir(parents=True, exist_ok=True)
    # 先完成全部转换，再落盘。替换时不沿原路径写入硬链接。
    if overwrite:
        from tempfile import NamedTemporaryFile
        with NamedTemporaryFile(dir=output.parent, delete=False) as tmp:
            tmp.write(html.encode("utf-8"))
        try:
            os.replace(tmp.name, output)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    else:
        with output.open("x", encoding="utf-8") as f:
            f.write(html)
    print(f"{output}  ·  {len(used)} 项媒体  ·  {output.stat().st_size:,} 字节")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--replace", action="store_true", help="替换已有的成品")
    args = parser.parse_args()
    try:
        build(args.source, args.output, args.replace)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
