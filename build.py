#!/usr/bin/env python3
"""
原型+文档一键打包分享工具

目录约定:
  pages/
    home/
      prototype.html   # 原型页面 (必需)
      doc.md           # PRD 文档 (必需)
    auth/
      login/
        prototype.html
        doc.md
    ...

配置文件 (可选, 放在项目根目录):
  project.json:
    {
      "name": "My App",
      "groups": {
        "主流程": ["home", "auth/login", "auth/register"],
        "设置": ["profile"]
      }
    }

  groups 同时控制: 分组归属、页面显示顺序、子文件夹路径。
  未在 groups 中列出的页面按文件夹名字母序追加到"默认"组。

输出:
  dist/  文件夹 + dist.zip
"""

import json
import markdown
import os
import shutil
import sys
import zipfile
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
PAGES_DIR = SCRIPT_DIR / "pages"
DIST_DIR = SCRIPT_DIR / "dist"
TEMPLATE_FILE = SCRIPT_DIR / "viewer_template.html"
CONFIG_FILE = SCRIPT_DIR / "project.json"

DEFAULT_CONFIG = {
    "name": "App Prototype",
    "groups": {}
}


def load_config():
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        DEFAULT_CONFIG.update(cfg)
    return DEFAULT_CONFIG


def _find_page_dir(rel_path):
    candidate = PAGES_DIR / rel_path
    if candidate.is_dir() and (candidate / "prototype.html").exists():
        return candidate
    return None


def _page_info(page_dir, rel_path, group):
    doc_file = page_dir / "doc.md"
    page_name = page_dir.name
    title_file = page_dir / "title.txt"
    if title_file.exists():
        page_name = title_file.read_text(encoding="utf-8").strip()

    has_doc = doc_file.exists()
    doc_html_body = ""
    if has_doc:
        md_converter = markdown.Markdown(extensions=["tables", "fenced_code", "toc"])
        doc_html_body = md_converter.convert(doc_file.read_text(encoding="utf-8"))
        md_converter.reset()

    return {
        "path": rel_path,
        "name": page_name,
        "group": group,
        "has_doc": has_doc,
        "doc_html": doc_html_body,
    }


def discover_pages(config):
    pages = []
    seen_paths = set()
    groups = config.get("groups", {})

    for group_name, page_list in groups.items():
        for rel_path in page_list:
            if rel_path in seen_paths:
                continue
            page_dir = _find_page_dir(rel_path)
            if page_dir:
                pages.append(_page_info(page_dir, rel_path, group_name))
                seen_paths.add(rel_path)
            else:
                print(f"  警告: groups 中的 '{rel_path}' 未找到对应目录")

    for page_dir in sorted(PAGES_DIR.rglob("prototype.html")):
        rel_path = str(page_dir.parent.relative_to(PAGES_DIR)).replace("\\", "/")
        if rel_path in seen_paths:
            continue
        seen_paths.add(rel_path)
        pages.append(_page_info(page_dir.parent, rel_path, "默认"))

    if not pages:
        print("错误: pages 目录下没有有效的页面")
        sys.exit(1)

    return pages


def generate_viewer(config, pages):
    with open(TEMPLATE_FILE, "r", encoding="utf-8") as f:
        template = f.read()

    nav_buttons = []
    for p in pages:
        nav_buttons.append(
            f'<button class="nav-btn" data-path="{p["path"]}" '
            f'onclick="navigateTo(\'{p["path"]}\')">{p["name"]}</button>'
        )

    template = template.replace("{{PROJECT_NAME}}", config["name"])
    template = template.replace("{{NAV_BUTTONS}}", "\n  ".join(nav_buttons))
    template = template.replace("{{PAGES_JSON}}", json.dumps(pages, ensure_ascii=False))

    output = DIST_DIR / "index.html"
    output.write_text(template, encoding="utf-8")
    print(f"  生成: index.html")


def copy_prototypes(pages):
    nav_script = ""
    nav_file = SCRIPT_DIR / "prototype-nav.js"
    if nav_file.exists():
        nav_script = "<script>" + nav_file.read_text(encoding="utf-8") + "</script>"

    hide_scrollbar_css = (
        "<style>"
        "html,html *{scrollbar-width:none}"
        "html::-webkit-scrollbar,html *::-webkit-scrollbar{display:none}"
        "</style>"
    )

    for page in pages:
        src = PAGES_DIR / page["path"] / "prototype.html"
        dst_dir = DIST_DIR / "pages" / page["path"]
        dst_dir.mkdir(parents=True, exist_ok=True)

        content = src.read_text(encoding="utf-8")
        content = content.replace("</body>", hide_scrollbar_css + nav_script + "\n</body>")
        dst = dst_dir / "prototype.html"
        dst.write_text(content, encoding="utf-8")

        assets_dir = PAGES_DIR / page["path"] / "assets"
        if assets_dir.exists():
            dst_assets = dst_dir / "assets"
            if dst_assets.exists():
                shutil.rmtree(dst_assets)
            shutil.copytree(assets_dir, dst_assets)

        print(f"  复制原型: {page['path']}/prototype.html (+nav)")


def copy_shared_assets():
    shared = SCRIPT_DIR / "assets"
    if shared.exists():
        dst = DIST_DIR / "assets"
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(shared, dst)
        print("  复制共享资源: assets/")
    shared_css = SCRIPT_DIR / "shared"
    if shared_css.exists():
        for target in [DIST_DIR / "shared", DIST_DIR / "pages" / "shared"]:
            if target.exists():
                shutil.rmtree(target)
            shutil.copytree(shared_css, target)
        print("  复制共享设计系统: shared/ -> dist/shared/ + dist/pages/shared/")


def create_zip():
    zip_path = SCRIPT_DIR / "dist.zip"
    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for file_path in DIST_DIR.rglob("*"):
            if file_path.is_file():
                arcname = file_path.relative_to(SCRIPT_DIR)
                zf.write(file_path, arcname)
    size_kb = zip_path.stat().st_size / 1024
    print(f"\n  输出: dist.zip ({size_kb:.1f} KB)")


def main():
    print("=" * 50)
    print("  原型+文档 一键打包")
    print("=" * 50)

    config = load_config()
    print(f"\n项目: {config['name']}")

    pages = discover_pages(config)
    print(f"发现 {len(pages)} 个页面:")
    for p in pages:
        doc_status = "有文档" if p["has_doc"] else "无文档"
        print(f"  - {p['name']} ({p['path']}) [{p['group']}] {doc_status}")

    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    DIST_DIR.mkdir(parents=True)

    print("\n构建中...")
    copy_prototypes(pages)
    copy_shared_assets()
    generate_viewer(config, pages)

    create_zip()
    print("\n完成! 解压 dist.zip 打开 index.html 即可查看")


if __name__ == "__main__":
    main()
