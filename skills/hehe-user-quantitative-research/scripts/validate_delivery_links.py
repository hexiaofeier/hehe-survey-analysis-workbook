"""Read-only delivery coverage, XLSX location and report-link checks.

Standard library only. See references/交付核对工具.md for schema version 1.
This complements validate_chart_library.py; it does not inspect native charts.
"""

import argparse
import html
import json
import posixpath
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile


STAGES = {"sample", "statistics", "charts", "report"}
CELL = re.compile(r"^\$?([A-Za-z]{1,3})\$?([1-9][0-9]*)$")
MANUAL_CHECKS = [
    "题目与主要维度清单确实来自已确认方案，未通过删减清单掩盖遗漏。",
    "登记的位置确实对应该题及该维度；数字、分母、权重和解释与确认结果一致。",
    "未出图或不适用的理由成立；图表原生结构另运行 validate_chart_library.py。",
    "实际打开报告和工作簿，核对图表、阅读布局及跳转行为。",
]


def _tag(node):
    return node.tag.rsplit("}", 1)[-1]


def _cell_address(value):
    match = CELL.fullmatch(value) if isinstance(value, str) else None
    if not match:
        return None
    column, row = match.groups()
    number = 0
    for letter in column.upper():
        number = number * 26 + ord(letter) - 64
    if number > 16384 or int(row) > 1048576:
        return None
    return column.upper() + row


def _unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"JSON 对象含重复字段：{key}")
        result[key] = value
    return result


class _HTMLLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.has_base = False

    def handle_starttag(self, tag, attrs):
        if tag == "base":
            self.has_base = True
            return
        self.links.extend(value for key, value in attrs
                          if key in {"href", "src"} and value)

    handle_startendtag = handle_starttag


def _markdown_links(text):
    """Extract links outside code, retaining list items and their continuations."""
    lines, fence, list_indents = [], None, []
    paragraph = False
    for line in text.splitlines():
        line = line.expandtabs(4)
        indent = len(line) - len(line.lstrip(" "))
        if fence is not None:
            token, base = fence
            if line.strip() and indent < base:
                fence = None  # An unindented line ends the enclosing list item.
            else:
                closing = re.match(r"^ {0,3}(`{3,}|~{3,}) *$", line[base:])
                if closing and closing[1][0] == token[0] and len(closing[1]) >= len(token):
                    fence = None
                continue
        if not line.strip():
            lines.append("")
            paragraph = False
            continue
        depth = len(list_indents)
        while depth and indent < list_indents[depth - 1]:
            depth -= 1
        base = list_indents[depth - 1] if depth else 0
        content = line[base:]
        starts_block = (re.match(
            r"^ {0,3}(?:#{1,6}(?: |$)|>|(?:[-+*]|[0-9]{1,9}[.)])(?: |$)|`{3,}|~{3,})", content) or
            re.fullmatch(r" {0,3}(?:_ *){3,}", content))
        lazy = paragraph and depth < len(list_indents) and not starts_block
        if lazy:
            # An unindented paragraph continuation retains its enclosing lists.
            base, content = list_indents[-1], line
        else:
            del list_indents[depth:]
        # Four spaces are code relative to the current list's content column,
        # rather than the document margin. Indentation cannot interrupt prose.
        if indent - base >= 4 and not paragraph:
            continue
        if (re.fullmatch(r" {0,3}(?:(?:\* *){3,}|(?:- *){3,}|(?:_ *){3,})", content) or
                (paragraph and not lazy and re.fullmatch(r" {0,3}(?:=+|-+) *", content))):
            lines.append(content)
            paragraph = False
            continue
        while True:
            item = re.match(r"^( {0,3})(?:[-+*]|[0-9]{1,9}[.)])(?:( +)(.*)|$)", content)
            if item is None:
                break
            paragraph = False
            if item[2] is None:
                base += item.end() + 1
            else:
                # Five or more spaces after a marker leave four code spaces.
                padding = len(item[2]) if item[3] and len(item[2]) <= 4 else 1
                base += item.start(2) + padding
            list_indents.append(base)
            content = line[base:]
        if len(content) - len(content.lstrip(" ")) >= 4 and not paragraph:
            continue
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", content)
        if marker and (marker[1][0] != "`" or "`" not in marker[2]):
            fence = marker[1], base
            paragraph = False
            continue
        lines.append(content)
        paragraph = bool(content.strip()) and not re.match(
            r"^ {0,3}#{1,6}(?: |$)", content)
    text = "\n".join(lines)
    text = re.sub(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)", "", text, flags=re.S)
    references = {}

    def label(value):
        return " ".join(value.split()).casefold()

    for match in re.finditer(r"^\s{0,3}\[([^\]]+)\]:\s*(?:<([^>]+)>|(\S+))", text, re.M):
        references[label(match.group(1))] = match.group(2) or match.group(3)
    links = []
    for match in re.finditer(r"\[([^\]\n]*)\]", text):
        end = match.end()
        if end < len(text) and text[end] == "(":
            start = end + 1
            while start < len(text) and text[start].isspace():
                start += 1
            if start < len(text) and text[start] == "<":
                stop = text.find(">", start + 1)
                if stop >= 0:
                    links.append(text[start + 1:stop])
                continue
            depth, stop = 0, start
            while stop < len(text):
                char = text[stop]
                if char == "\\" and stop + 1 < len(text):
                    stop += 2
                    continue
                if char == "(":
                    depth += 1
                elif char == ")":
                    if depth == 0:
                        break
                    depth -= 1
                elif char.isspace() and depth == 0:
                    break
                stop += 1
            if stop > start:
                links.append(re.sub(r"\\([() ])", r"\1", text[start:stop]))
        elif end < len(text) and text[end] == "[":
            stop = text.find("]", end + 1)
            key = label(text[end + 1:stop] or match.group(1)) if stop >= 0 else ""
            if key in references:
                links.append(references[key])
        elif end >= len(text) or text[end] != ":":
            key = label(match.group(1))
            if key in references:
                links.append(references[key])
    return text, links


def validate_delivery(path):
    """Return findings. Never write to the manifest or any delivery file."""
    path = Path(path).resolve()
    report = {"input": str(path), "schema_version": 1, "passed": False,
              "errors": [], "warnings": [], "manual_checks": MANUAL_CHECKS[:],
              "counts": {"expected_pairs": 0, "recorded_pairs": 0,
                         "workbooks": 0, "result_cells": 0,
                         "reports": 0, "relative_links": 0}}

    def issue(code, location, detail, level="errors"):
        report[level].append({"code": code, "location": location, "detail": detail})

    def strings(value, location, allow_empty=True):
        if not isinstance(value, list) or any(not isinstance(v, str) or not v.strip() for v in value):
            issue("invalid_list", location, "须为非空字符串组成的列表。")
            return []
        if not allow_empty and not value:
            issue("empty_list", location, "此环节须提供至少一项。")
        if len(value) != len(set(value)):
            issue("duplicate_values", location, "列表存在重复项。")
        return list(dict.fromkeys(value))

    def local_file(value, location):
        if not isinstance(value, str) or not value.strip():
            issue("missing_file_path", location, "须填写文件路径。")
            return None
        candidate = Path(value)
        candidate = (path.parent / candidate).resolve() if not candidate.is_absolute() else candidate.resolve()
        if not candidate.is_file():
            issue("missing_file", location, str(candidate))
            return None
        return candidate

    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique_object)
    except (OSError, ValueError) as exc:
        issue("invalid_manifest", "input", str(exc))
        return report
    if not isinstance(data, dict):
        issue("invalid_manifest", "input", "JSON 顶层须为对象。")
        return report
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        issue("unsupported_schema", "schema_version", "目前仅支持整数 1。")
    stages = strings(data.get("stages"), "stages", allow_empty=False)
    for stage in stages:
        if stage not in STAGES:
            issue("unknown_stage", "stages", stage)
    active = set(stages) & {"statistics", "charts"}
    questions = strings(data.get("questions", []), "questions", allow_empty=not active)
    if active and "main_dimensions" not in data:
        issue("missing_main_dimensions", "main_dimensions", "须显式填写已确认主要维度；仅总体时填写 []。")
    dimensions = strings(data.get("main_dimensions", []), "main_dimensions")
    if "overall" in dimensions:
        issue("reserved_dimension", "main_dimensions", "overall 保留给总体，不列入主要维度。")
    expected = {(q, d) for q in questions for d in ["overall"] + dimensions} if active else set()
    report["counts"]["expected_pairs"] = len(expected)

    files = strings(data.get("files", []), "files", allow_empty="sample" not in stages)
    for index, value in enumerate(files):
        local_file(value, f"files[{index}]")

    books, cells = {}, {}

    def workbook(value, location):
        book = local_file(value, location)
        if book is None:
            return None
        if book not in books:
            try:
                with ZipFile(book) as archive:
                    relationships = {}
                    for node in ET.fromstring(archive.read("xl/_rels/workbook.xml.rels")):
                        if node.get("TargetMode") != "External":
                            target = unquote(node.get("Target", ""))
                            relationships[node.get("Id")] = (target.lstrip("/") if target.startswith("/") else
                                posixpath.normpath(posixpath.join("xl", target)))
                    sheets = {}
                    for node in ET.fromstring(archive.read("xl/workbook.xml")).iter():
                        if _tag(node) == "sheet":
                            rel = next((v for k, v in node.attrib.items() if k.endswith("}id")), None)
                            part = relationships.get(rel)
                            if part not in archive.namelist():
                                raise ValueError(f"工作表部件不存在：{node.get('name')}")
                            sheets[node.get("name")] = part
                books[book] = sheets
                report["counts"]["workbooks"] += 1
            except (OSError, BadZipFile, KeyError, ValueError, ET.ParseError) as exc:
                books[book] = None
                issue("unreadable_workbook", location, str(exc))
        return book if books[book] is not None else None

    def check_location(value, location, require_cells):
        if not isinstance(value, dict):
            issue("invalid_location", location, "须为包含 workbook、sheet 的对象。")
            return None
        book = workbook(value.get("workbook"), location + ".workbook")
        sheet = value.get("sheet")
        if not isinstance(sheet, str) or not sheet.strip():
            issue("missing_sheet_name", location, "须填写工作表名称。")
            return None
        if book is None:
            return None
        if sheet not in books[book]:
            issue("missing_sheet", location, f"{book.name}：{sheet}")
            return None
        addresses = strings(value.get("cells", []), location + ".cells", allow_empty=not require_cells)
        if addresses and (book, sheet) not in cells:
            try:
                with ZipFile(book) as archive:
                    root = ET.fromstring(archive.read(books[book][sheet]))
                    cells[book, sheet] = {node.get("r"): node for node in root.iter() if _tag(node) == "c"}
            except (OSError, BadZipFile, KeyError, ET.ParseError) as exc:
                issue("unreadable_sheet", location, str(exc))
                return None
        for address in addresses:
            normalized = _cell_address(address)
            if normalized is None:
                issue("invalid_cell_address", location, address + "：只支持单个 A1 地址。")
                continue
            report["counts"]["result_cells"] += 1
            node = cells[book, sheet].get(normalized)
            if node is None or not any(_tag(n) == "f" or (_tag(n) in {"v", "t"} and n.text is not None)
                                       for n in node.iter()):
                issue("missing_result_cell", location, f"{sheet}!{normalized} 不存在或只有空白格式。")
            elif node.get("t") == "e":
                issue("error_result_cell", location, f"{sheet}!{normalized} 含 Excel 错误值。")
        return book, sheet

    dimension_sheets = data.get("dimension_sheets", {})
    sheet_mapping = {}
    if "charts" in stages:
        if not isinstance(dimension_sheets, dict):
            issue("invalid_dimension_sheets", "dimension_sheets", "须为维度 ID 到 workbook、sheet 的映射。")
            dimension_sheets = {}
        for dimension in dimensions:
            if dimension not in dimension_sheets:
                issue("missing_dimension_sheet", "dimension_sheets", dimension)
        used = {}
        for dimension, value in dimension_sheets.items():
            if dimension not in dimensions + ["overall"]:
                issue("unknown_dimension_sheet", "dimension_sheets", dimension)
            target = check_location(value, "dimension_sheets." + dimension, False)
            if target is not None:
                if target in used:
                    issue("shared_dimension_sheet", "dimension_sheets", f"{dimension} 与 {used[target]} 共用 {target[1]}。")
                used[target] = dimension
                sheet_mapping[dimension] = target

    coverage = data.get("coverage", [])
    if not isinstance(coverage, list):
        issue("invalid_coverage", "coverage", "须为列表。")
        coverage = []
    seen = set()
    for index, row in enumerate(coverage):
        location = f"coverage[{index}]"
        if not isinstance(row, dict) or not isinstance(row.get("question"), str) or not isinstance(row.get("dimension"), str):
            issue("invalid_coverage_row", location, "须填写字符串 question 与 dimension。")
            continue
        pair = row["question"], row["dimension"]
        if pair in seen:
            issue("duplicate_coverage", location, str(pair))
        seen.add(pair)
        if active and pair not in expected:
            issue("unexpected_coverage", location, str(pair))
        for stage in sorted(active):
            entry = row.get(stage)
            where = location + "." + stage
            if not isinstance(entry, dict):
                issue("missing_stage_coverage", where, str(pair))
                continue
            status = entry.get("status")
            allowed = {"present", "not_applicable"} | ({"not_plotted"} if stage == "charts" else set())
            if not isinstance(status, str) or status not in allowed:
                issue("invalid_status", where, "须使用 " + ", ".join(sorted(allowed)))
                continue
            if status != "present" and (not isinstance(entry.get("reason"), str) or not entry["reason"].strip()):
                issue("missing_reason", where, "未交叉、未出图或不适用均须填写具体 reason。")
            if status == "present" or any(key in entry for key in ("workbook", "sheet", "cells")):
                separate_source = stage == "charts" and "source" in entry
                target = check_location(entry, where, not separate_source)
                if separate_source:
                    check_location(entry["source"], where + ".source", True)
                if stage == "charts" and target and pair[1] in sheet_mapping and target != sheet_mapping[pair[1]]:
                    issue("wrong_dimension_sheet", where, f"{pair[1]} 的结果须位于已登记的独立工作表。")
            elif stage == "charts" and "source" in entry:
                check_location(entry["source"], where + ".source", True)
    report["counts"]["recorded_pairs"] = len(seen)
    for pair in sorted(expected - seen):
        issue("missing_coverage", "coverage", f"缺少题目 {pair[0]} × 维度 {pair[1]}。")

    reports = strings(data.get("reports", []), "reports", allow_empty="report" not in stages)
    for index, value in enumerate(reports):
        document = local_file(value, f"reports[{index}]")
        if document is None:
            continue
        if document.suffix.lower() not in {".md", ".markdown", ".html", ".htm"}:
            issue("unsupported_report", str(document), "支持 UTF-8 Markdown 或 HTML。")
            continue
        try:
            source = document.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            issue("unreadable_report", str(document), str(exc))
            continue
        report["counts"]["reports"] += 1
        links = []
        if document.suffix.lower() in {".md", ".markdown"}:
            source, links = _markdown_links(source)
        parser = _HTMLLinks()
        parser.feed(source)
        if parser.has_base:
            issue("unsupported_html_base", str(document), "存在 base 标签；须去除或人工明确链接根目录后再核对。")
        for link in dict.fromkeys(links + parser.links):
            link = html.unescape(link).strip()
            if not link or link.startswith(("#", "//")):
                continue
            if re.match(r"^[A-Za-z]:[\\/]", link) or link.startswith(("/", "\\")) or link.lower().startswith("file:"):
                issue("absolute_report_link", str(document), link + "：附件须使用相对路径。")
                continue
            try:
                parts = urlsplit(link)
            except ValueError:
                issue("invalid_report_link", str(document), link)
                continue
            if parts.scheme or not parts.path:
                continue
            report["counts"]["relative_links"] += 1
            target = (document.parent / unquote(parts.path).replace("\\", "/")).resolve()
            if not target.is_file():
                issue("broken_report_link", str(document), link + " -> " + str(target))
            elif target.suffix.lower() == ".xlsx" and parts.fragment:
                fragment = unquote(parts.fragment)
                if "!" in fragment:
                    sheet, address = fragment.rsplit("!", 1)
                    if sheet.startswith("'") and sheet.endswith("'"):
                        sheet = sheet[1:-1].replace("''", "'")
                    check_location({"workbook": str(target), "sheet": sheet, "cells": [address]},
                                   str(document) + " -> " + link, True)
                else:
                    issue("unverified_workbook_fragment", str(document), link,
                          level="warnings")
    report["passed"] = not report["errors"]
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="UTF-8 JSON 交接记录。")
    parser.add_argument("--output", help="可选的新建 JSON 核对结果；已存在时拒绝覆盖。")
    args = parser.parse_args()
    report = validate_delivery(args.input)
    output = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        try:
            with Path(args.output).open("x", encoding="utf-8") as stream:
                stream.write(output)
        except OSError as exc:
            print(f"无法新建核对结果：{exc}", file=sys.stderr)
            return 2
    else:
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        print(output, end="")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
