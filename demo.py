"""Run the offline example with mock video metadata and supplied summaries."""

import argparse
import json
from pathlib import Path
import re


def run(input_path: Path, vault: Path) -> None:
    records = json.loads(input_path.read_text(encoding="utf-8"))
    if not isinstance(records, list):
        raise ValueError("输入必须是 JSON 数组")

    ready = {}
    for record in records:
        video_id = record["id"]
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", video_id):
            raise ValueError(f"无效视频 ID：{video_id!r}")
        if record["summary"].strip():
            ready.setdefault(video_id, record)

    queue = sorted(
        ready.values(), key=lambda item: (item["category"] != "知识", -item["likes"])
    )
    notes = vault / "视频摘要"
    notes.mkdir(parents=True, exist_ok=True)
    links = ["# 视频摘要索引", ""]
    created = 0
    for record in queue:
        note = notes / f'{record["id"]}.md'
        if not note.exists():
            note.write_text(
                f'# {record["title"]}\n\n'
                f'分类：{record["category"]}\n\n'
                f'来源：{record["source"]}\n\n'
                f'## 摘要\n\n{record["summary"]}\n',
                encoding="utf-8",
            )
            created += 1
        links.append(f'- [[视频摘要/{note.stem}|{record["title"]}]]')

    (vault / "索引.md").write_text("\n".join(links) + "\n", encoding="utf-8")
    print(f"输入 {len(records)} 条，有效去重 {len(queue)} 条，新写入 {created} 篇。")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("vault", type=Path)
    args = parser.parse_args()
    run(args.input, args.vault)
