"""test 站：檢查 content/ 裡每篇文章的 frontmatter。

規則（AGENTS.md「content/ 的規則」第 1 點）：
1. 每篇文章都要有 title。
2. 每篇文章都要有 date，格式 YYYY-MM-DD。content/index.md（首頁）例外。
有任何一篇不合格，就印出哪個檔、缺什麼，並以失敗結束，deploy 就不會跑。
"""
import datetime
import pathlib
import sys

import yaml

CONTENT = pathlib.Path("content")
errors = []
checked = 0

for path in sorted(CONTENT.rglob("*.md")):
    checked += 1
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        errors.append(f"{path}：開頭沒有 frontmatter（--- 包起來的區塊）")
        continue
    parts = text.split("---", 2)
    if len(parts) < 3:
        errors.append(f"{path}：frontmatter 沒有結尾的 ---")
        continue
    try:
        meta = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError as e:
        errors.append(f"{path}：frontmatter 格式錯誤（{e}）")
        continue
    if not str(meta.get("title") or "").strip():
        errors.append(f"{path}：缺少 title")
    if path == CONTENT / "index.md":
        continue
    date = meta.get("date")
    if isinstance(date, (datetime.date, datetime.datetime)):
        continue
    try:
        datetime.date.fromisoformat(str(date))
    except ValueError:
        errors.append(f"{path}：缺少 date，或格式不是 YYYY-MM-DD（目前是 {date!r}）")

print(f"檢查了 {checked} 篇文章")
if errors:
    print("不合格：")
    for e in errors:
        print("  - " + e)
    sys.exit(1)
print("全部通過")
