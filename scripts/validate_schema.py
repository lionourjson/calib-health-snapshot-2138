"""Compare the live PostgreSQL columns with the documented dictionary and scan names."""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

from sqlalchemy import create_engine, inspect

ROOT = Path(__file__).resolve().parents[1]
DICT = ROOT / "docs" / "data_dict.md"
SENSITIVE = re.compile(r"(^|[_-])(name|company[_-]?name|uscc|credit[_-]?code|mobile|phone|contact|联系人|名称|统一社会信用代码)([_-]|$)", re.I)


def documented_fields() -> list[str]:
    text = DICT.read_text(encoding="utf-8")
    fields = re.findall(r"^### `([^`]+)`$", text, flags=re.M)
    for field in fields:
        section = text.split(f"### `{field}`", 1)[1].split("\n### ", 1)[0]
        for label in ("定义", "来源与口径", "取值范围", "缺失处理"):
            if f"**{label}：**" not in section:
                raise ValueError(f"{field} 缺少{label}")
    return fields


def main() -> int:
    fields = documented_fields()
    if len(fields) != len(set(fields)):
        raise ValueError("数据字典包含重复字段")
    if not os.getenv("DATABASE_URL"):
        raise RuntimeError("必须通过 DATABASE_URL 连接迁移后的 PostgreSQL")
    engine = create_engine(os.environ["DATABASE_URL"])
    inspector = inspect(engine)
    if not inspector.has_table("health_snapshot", schema="calib"):
        raise RuntimeError("calib.health_snapshot 不存在")
    columns = [column["name"] for column in inspector.get_columns("health_snapshot", schema="calib")]
    if fields != columns:
        raise RuntimeError(f"字段/顺序不一致：字典={fields!r} 数据库={columns!r}")
    sensitive = [name for name in columns if SENSITIVE.search(name)]
    if sensitive:
        raise RuntimeError(f"敏感字段名命中：{sensitive!r}")
    print(f"PASS: calib.health_snapshot 与数据字典逐列一致（{len(columns)} 列）")
    print(f"PASS: 敏感字段名扫描（{len(SENSITIVE.findall(' '.join(columns)))} 命中）")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        raise SystemExit(1)
