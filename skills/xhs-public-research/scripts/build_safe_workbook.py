import argparse
import json
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


SAFE_COLUMNS = [
    "样本序号",
    "搜索词",
    "城市",
    "账号名",
    "账号类型",
    "内容方向",
    "商业属性",
    "内容/评论观察摘要（无联系方式）",
    "备注",
]

FORBIDDEN_FIELD_KEYWORDS = [
    "小红书号",
    "账号链接",
    "笔记链接",
    "二维码",
    "微信",
    "微信群",
    "手机号",
    "邮箱",
    "联系方式",
    "url",
    "link",
]


def load_rows(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("Input JSON must be a list of row objects.")
    for item in data:
        if not isinstance(item, dict):
            raise ValueError("Each sample must be a JSON object.")
    return data


def has_forbidden_key(row: dict) -> bool:
    safe_column_set = set(SAFE_COLUMNS)
    for key in row:
        if key in safe_column_set:
            continue
        lowered = str(key).lower()
        if any(token.lower() in lowered for token in FORBIDDEN_FIELD_KEYWORDS):
            return True
    return False


def normalize_rows(rows: list[dict], drop_accounts: set[str]) -> list[dict]:
    safe_rows = []
    for row in rows:
        if has_forbidden_key(row):
            raise ValueError(f"Forbidden field detected: {sorted(row.keys())}")
        account = str(row.get("账号名", "")).strip()
        if account.lower() in drop_accounts:
            continue
        safe_rows.append({col: row.get(col, "") for col in SAFE_COLUMNS if col != "样本序号"})

    for index, row in enumerate(safe_rows, start=1):
        row["样本序号"] = index
    return safe_rows


def style_sheet(ws):
    header_fill = PatternFill("solid", fgColor="D9EAF7")
    for cell in ws[1]:
        cell.font = Font(bold=True)
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    widths = [10, 18, 14, 22, 18, 20, 18, 52, 34]
    for idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(idx)].width = width
    for row in ws.iter_rows(min_row=2):
        for cell in row:
            cell.alignment = Alignment(vertical="top", wrap_text=True)


def build_workbook(rows: list[dict], out: Path):
    wb = Workbook()
    ws = wb.active
    ws.title = "Samples"
    ws.append(SAFE_COLUMNS)
    for row in rows:
        ws.append([row.get(col, "") for col in SAFE_COLUMNS])
    style_sheet(ws)

    summary = wb.create_sheet("Summary")
    summary.append(["项目", "内容"])
    summary.append(["样本总数", len(rows)])
    summary.append(["生成日期", date.today().isoformat()])
    summary.append(["安全边界", "公开搜索结果卡片级样本；未记录联系方式、二维码、小红书号、账号链接或笔记链接。"])
    summary.append(["处理说明", "按账号名完全匹配规则清洗；样本序号已重排。"])
    style_sheet(summary)
    summary.column_dimensions["A"].width = 18
    summary.column_dimensions["B"].width = 80

    rules = wb.create_sheet("Rules")
    rules.append(["规则"])
    for text in [
        "本表仅用于公开内容生态观察。",
        "不得记录二维码、微信号、微信群号、手机号、邮箱、小红书号、账号链接、笔记链接。",
        "摘要字段只能概括内容，不可转写联系方式或可直接定位的信息。",
        "如需删除账号名，使用完全匹配规则，避免误删包含同名片段的账号。",
    ]:
        rules.append([text])
    rules.column_dimensions["A"].width = 100
    for cell in rules["A"]:
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    rules["A1"].font = Font(bold=True)
    rules["A1"].fill = PatternFill("solid", fgColor="F7E3D9")

    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--drop-account", action="append", default=[])
    args = parser.parse_args()

    drop_accounts = {item.strip().lower() for item in args.drop_account if item.strip()}
    rows = normalize_rows(load_rows(args.input), drop_accounts)
    build_workbook(rows, args.output)
    print(f"saved={args.output} rows={len(rows)}")


if __name__ == "__main__":
    main()
