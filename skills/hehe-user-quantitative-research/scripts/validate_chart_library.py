"""Read-only XLSX chart checks using ZIP/XML; no Excel or third-party packages.

CLI: python validate_chart_library.py --input book.xlsx --output check.json
Optional --palette accepts comma-separated #RRGGBB colors for a user palette.
Checks explicit A1 chart references, series lengths, numeric/string caches against
their source cells, zero/missing conflicts, explicit series colors, and chart
titles/textboxes with metadata labels.
--metadata-mode manual-group leaves absent chart metadata as a warning requiring
manual verification that chart and explanation are copied together. Zero charts
also require a manual expected-count check rather than automatically failing.
It does NOT verify statistical significance, source-report equality, dimension
coverage, split completeness, metadata truth, or visual layout/readability.
Unsupported reference expressions fail with a concrete error, not a false pass.
"""

import argparse
import json
import posixpath
import re
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import BadZipFile, ZipFile

from chart_layout import PALETTE

NS = {"c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
      "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
      "s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
CELL_RANGE = re.compile(r"^(?:'((?:[^']|'')+)'|([^'!\[\]]+))!\$?([A-Za-z]{1,3})\$?([1-9]\d*)"
                        r"(?::\$?([A-Za-z]{1,3})\$?([1-9]\d*))?$")
NUMERIC_REL_TOLERANCE = Decimal("1e-9")
NUMERIC_ABS_TOLERANCE = Decimal("1e-12")


def _number(text):
    try:
        value = Decimal(text)
        return value if value.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def _numbers_equal(source, cached):
    """Allow serialization roundoff for nonzero values; keep true zero exact."""
    if source == cached:
        return True
    if source == 0 or cached == 0:
        return False
    return abs(source - cached) <= max(
        NUMERIC_ABS_TOLERANCE,
        NUMERIC_REL_TOLERANCE * max(abs(source), abs(cached)))


def _column(label):
    number = 0
    for letter in label.upper():
        number = number * 26 + ord(letter) - 64
    return number


def _column_label(number):
    label = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        label = chr(65 + remainder) + label
    return label


def _relationships(archive, part):
    path = posixpath.join(posixpath.dirname(part), "_rels", posixpath.basename(part) + ".rels")
    if path not in archive.namelist():
        return {}
    result = {}
    for node in ET.fromstring(archive.read(path)):
        if node.get("TargetMode") == "External":
            continue
        target = node.get("Target", "")
        result[node.get("Id")] = (target.lstrip("/") if target.startswith("/") else
                                 posixpath.normpath(posixpath.join(posixpath.dirname(part), target)))
    return result


def validate_workbook(path, palette=None, metadata_mode="chart"):
    """Return JSON-serializable findings; the input is only opened for reading."""
    if metadata_mode not in ("chart", "manual-group"):
        raise ValueError("metadata_mode must be chart or manual-group")
    colors = {color.lstrip("#").upper() for color in (palette if palette is not None else PALETTE)}
    if not colors or any(not re.fullmatch(r"[0-9A-F]{6}", color) for color in colors):
        raise ValueError("palette must contain #RRGGBB colors")
    report = {"input": str(Path(path).resolve()), "metadata_mode": metadata_mode,
              "passed": False, "errors": [], "warnings": [],
              "counts": {"charts": 0, "series": 0, "references": 0,
                         "zero_missing_positions_checked": 0, "chart_textboxes": 0,
                         "numeric_positions_compared": 0, "category_positions_compared": 0},
              "numeric_tolerance": {"relative": str(NUMERIC_REL_TOLERANCE),
                                    "absolute": str(NUMERIC_ABS_TOLERANCE), "zero": "exact"},
              "manual_checks": ["Question and main-dimension coverage against confirmed results",
                                "All categories and series retained across split charts",
                                "All source statistics and metadata content are accurate",
                                "Statistical significance and missing/not-tested meanings",
                                "Actual Excel/PPT appearance, text legibility and overlap"]}
    if metadata_mode == "manual-group":
        report["manual_checks"].append("Manually verify grouped copying preserves each chart together with its metadata explanation")

    def issue(level, code, part, detail):
        report[level].append({"code": code, "part": part, "detail": detail})

    try:
        with ZipFile(path) as archive:
            members = set(archive.namelist())
            workbook = ET.fromstring(archive.read("xl/workbook.xml"))
            workbook_rels = _relationships(archive, "xl/workbook.xml")
            sheets = {}
            for node in workbook.findall("s:sheets/s:sheet", NS):
                part = workbook_rels.get(node.get("{" + NS["r"] + "}id"))
                if part not in members:
                    issue("errors", "missing_sheet_part", "xl/workbook.xml", node.get("name"))
                else:
                    sheets[node.get("name")] = part
            cell_cache = {}
            shared_strings = []
            if "xl/sharedStrings.xml" in members:
                string_table = ET.fromstring(archive.read("xl/sharedStrings.xml"))
                shared_strings = ["".join(node.text or "" for node in item.findall(".//s:t", NS))
                                  for item in string_table.findall("s:si", NS)]

            def reference_values(formula, part):
                report["counts"]["references"] += 1
                match = CELL_RANGE.fullmatch((formula or "").lstrip("="))
                if not match:
                    issue("errors", "unsupported_or_broken_reference", part, formula or "empty formula")
                    return None
                quoted, plain, col1, row1, col2, row2 = match.groups()
                sheet = quoted.replace("''", "'") if quoted is not None else plain
                if sheet not in sheets:
                    issue("errors", "missing_reference_sheet", part, formula)
                    return None
                c1, r1 = _column(col1), int(row1)
                c2, r2 = _column(col2 or col1), int(row2 or row1)
                if (c2 < c1 or r2 < r1 or c2 > 16384 or r2 > 1048576
                        or (c1 != c2 and r1 != r2)):
                    issue("errors", "invalid_or_nonvector_range", part, formula)
                    return None
                if sheet not in cell_cache:
                    tree = ET.fromstring(archive.read(sheets[sheet]))
                    cell_cache[sheet] = {cell.get("r"): cell for cell in tree.findall(".//s:sheetData/s:row/s:c", NS)}
                result = []
                for row in range(r1, r2 + 1):
                    for column in range(c1, c2 + 1):
                        address = f"{_column_label(column)}{row}"
                        cell = cell_cache[sheet].get(address)
                        if cell is None:
                            result.append(("missing", None))
                            continue
                        value = cell.findtext("s:v", default=None, namespaces=NS)
                        if cell.get("t") == "e":
                            issue("errors", "source_cell_error", part,
                                  f"{sheet}!{address}: {value or 'Excel error without cached text'}")
                            result.append(("source_error", value))
                        elif cell.find("s:f", NS) is not None and value is None:
                            result.append(("unresolved_formula", None))
                        elif cell.get("t") == "s":
                            try:
                                index = int(value)
                                if not 0 <= index < len(shared_strings):
                                    raise ValueError("shared string index out of range")
                                result.append(("text", shared_strings[index]))
                            except (ValueError, TypeError):
                                issue("errors", "invalid_shared_string", sheets[sheet], address)
                                result.append(("nonnumeric", None))
                        elif cell.get("t") == "inlineStr":
                            result.append(("text", "".join(node.text or "" for node in
                                                           cell.findall("s:is//s:t", NS))))
                        elif cell.get("t") == "str":
                            result.append(("text", value or ""))
                        elif cell.get("t") == "b":
                            result.append(("nonnumeric", None))
                        else:
                            number = _number(value)
                            result.append(("numeric" if number is not None else "missing", number))
                return result

            # Excel may relocate charts to xl/drawings/charts when saving.
            charts = set()
            if "[Content_Types].xml" in members:
                for node in ET.fromstring(archive.read("[Content_Types].xml")):
                    if node.get("ContentType") == "application/vnd.openxmlformats-officedocument.drawingml.chart+xml":
                        target = node.get("PartName", "").lstrip("/")
                        if target not in members:
                            issue("errors", "missing_chart_part", "[Content_Types].xml", target)
                        else:
                            charts.add(target)
            charts.update(name for name in members if re.fullmatch(r"xl/(?:drawings/)?charts/chart\d+\.xml", name))
            charts = sorted(charts)
            report["counts"]["charts"] = len(charts)
            if not charts:
                issue("warnings", "no_native_charts", "workbook",
                      "No native chart XML found; manually confirm expected chart count and retained result tables")
                report["manual_checks"].append("Confirm zero charts matches the plan, including table-only screeners or heatmaps")
            for part in charts:
                chart = ET.fromstring(archive.read(part))
                references = {}
                numeric_category_refs = {id(reference) for reference in
                                         chart.findall(".//c:cat/c:numRef", NS)}
                for reference_type in ("numRef", "strRef", "multiLvlStrRef"):
                    for reference in chart.findall(f".//c:{reference_type}", NS):
                        formula = reference.findtext("c:f", default="", namespaces=NS)
                        source = reference_values(formula, part)
                        references[id(reference)] = source
                        if source is None:
                            continue
                        if id(reference) in numeric_category_refs:
                            # Formula helpers can cache a numeric category as text.
                            # Coerce only cat/numRef, never numeric value series.
                            converted = []
                            for state, value in source:
                                number = _number(value) if state == "text" else None
                                converted.append(("numeric", number) if number is not None else (state, value))
                            source = converted
                        if reference_type == "multiLvlStrRef":
                            issue("warnings", "multilevel_category_cache_manual_check", part,
                                  f"{formula}; multi-level category cache requires manual comparison")
                            continue
                        if reference_type == "strRef":
                            cache = reference.find("c:strCache", NS)
                            if cache is None:
                                issue("warnings", "string_cache_unavailable", part, formula)
                                continue
                            cache_count = cache.find("c:ptCount", NS)
                            if cache_count is not None and int(cache_count.get("val", "-1")) != len(source):
                                issue("errors", "cache_length_mismatch", part, formula)
                            points = {int(point.get("idx")): point.findtext("c:v", default="", namespaces=NS)
                                      for point in cache.findall("c:pt", NS)}
                            if any(index < 0 or index >= len(source) for index in points):
                                issue("errors", "cache_index_out_of_range", part, formula)
                            for index, (state, value) in enumerate(source):
                                cached = points.get(index)
                                detail = f"{formula}, point {index}"
                                if state == "source_error":
                                    continue
                                if state == "unresolved_formula":
                                    issue("warnings", "source_formula_cache_unavailable", part, detail)
                                    continue
                                if state == "nonnumeric":
                                    issue("warnings", "category_source_unverifiable", part, detail)
                                    continue
                                report["counts"]["category_positions_compared"] += 1
                                if state == "numeric":
                                    cached_number = _number(cached)
                                    same = cached_number is not None and _numbers_equal(value, cached_number)
                                elif state == "text":
                                    same = (cached or "") == value
                                else:
                                    same = cached in (None, "")
                                if not same:
                                    issue("errors", "category_cache_mismatch", part,
                                          f"{detail}: source={value!r}, cached={cached!r}")
                            continue
                        blank_mode = chart.find("c:chart/c:dispBlanksAs", NS)
                        if blank_mode is not None and blank_mode.get("val") == "zero" and any(
                                state == "missing" for state, _ in source):
                            issue("errors", "missing_rendered_as_zero", part, formula)
                        cache = reference.find("c:numCache", NS)
                        if cache is None:
                            issue("warnings", "numeric_cache_unavailable", part, formula)
                            continue
                        cache_count = cache.find("c:ptCount", NS)
                        if cache_count is not None and int(cache_count.get("val", "-1")) != len(source):
                            issue("errors", "cache_length_mismatch", part, formula)
                        points = {int(point.get("idx")): _number(point.findtext("c:v", namespaces=NS))
                                  for point in cache.findall("c:pt", NS)}
                        if any(index < 0 or index >= len(source) for index in points):
                            issue("errors", "cache_index_out_of_range", part, formula)
                        for index, (state, number) in enumerate(source):
                            cached = points.get(index)
                            if state == "source_error":
                                continue
                            if state == "unresolved_formula":
                                issue("warnings", "source_formula_cache_unavailable", part, f"{formula}, point {index}")
                            elif state == "numeric":
                                report["counts"]["zero_missing_positions_checked"] += 1
                                if number == 0 and cached is None:
                                    issue("errors", "zero_cached_as_missing", part, f"{formula}, point {index}")
                                elif cached is None:
                                    issue("errors", "numeric_cached_as_missing", part, f"{formula}, point {index}")
                                else:
                                    report["counts"]["numeric_positions_compared"] += 1
                                    if not _numbers_equal(number, cached):
                                        issue("errors", "numeric_cache_mismatch", part,
                                              f"{formula}, point {index}: source={number}, cached={cached}")
                            else:
                                report["counts"]["zero_missing_positions_checked"] += 1
                                if cached == 0:
                                    issue("errors", "missing_cached_as_zero", part, f"{formula}, point {index}")
                                elif cached is not None:
                                    issue("errors", "missing_cached_as_number", part, f"{formula}, point {index}")

                for parent in chart.iter():
                    for series in parent.findall("c:ser", NS):
                        report["counts"]["series"] += 1
                        lengths = {}
                        for role in ("cat", "val", "xVal", "yVal", "bubbleSize"):
                            data = series.find(f"c:{role}", NS)
                            if data is None:
                                continue
                            for reference in data:
                                if id(reference) in references and references[id(reference)] is not None:
                                    lengths[role] = len(references[id(reference)])
                            for literal in list(data):
                                if literal.tag.endswith(("}numLit", "}strLit")):
                                    count = literal.find("c:ptCount", NS)
                                    if count is not None:
                                        lengths[role] = int(count.get("val"))
                        if len(set(lengths.values())) > 1:
                            issue("errors", "series_length_mismatch", part, str(lengths))
                        color_nodes = series.findall("c:spPr/a:solidFill/*", NS)
                        if not color_nodes and parent.tag.endswith(("}lineChart", "}scatterChart", "}radarChart")):
                            color_nodes = series.findall("c:spPr/a:ln/a:solidFill/*", NS)
                        point_colors = series.findall("c:dPt/c:spPr/a:solidFill/*", NS)
                        marker_colors = (series.findall("c:marker/c:spPr/a:solidFill/*", NS)
                                         + series.findall("c:marker/c:spPr/a:ln/a:solidFill/*", NS)
                                         + series.findall("c:dPt/c:marker/c:spPr/a:solidFill/*", NS)
                                         + series.findall("c:dPt/c:marker/c:spPr/a:ln/a:solidFill/*", NS))
                        if not color_nodes and not point_colors and not marker_colors:
                            issue("errors", "series_color_unverifiable", part, "Explicit series/point RGB color required")
                        for node in color_nodes + point_colors + marker_colors:
                            if node.tag != "{" + NS["a"] + "}srgbClr" or node.get("val", "").upper() not in colors:
                                issue("errors", "color_outside_palette", part, node.get("val", "unknown color"))

                texts = ["".join(node.text or "" for node in chart.findall("c:chart/c:title//a:t", NS))]
                relationships = _relationships(archive, part)
                for shape_ref in chart.findall(".//c:userShapes", NS):
                    target = relationships.get(shape_ref.get("{" + NS["r"] + "}id"))
                    if target not in members:
                        issue("errors", "missing_chart_drawing", part, str(target))
                        continue
                    drawing = ET.fromstring(archive.read(target))
                    for shape in drawing.iter():
                        if shape.tag.endswith("}sp"):
                            shape_text = "".join(node.text or "" for node in shape.findall(".//a:t", NS))
                            if shape_text:
                                report["counts"]["chart_textboxes"] += 1
                                texts.append(shape_text)
                combined = "\n".join(texts)
                missing_labels = [label for label in ("样本量", "单位", "来源", "时期") if label not in combined]
                if missing_labels:
                    detail = "Missing chart title/textbox labels: " + "、".join(missing_labels)
                    if metadata_mode == "manual-group":
                        detail += "; manually verify grouped copying preserves the chart and its metadata explanation"
                    issue("warnings" if metadata_mode == "manual-group" else "errors",
                          "chart_metadata_missing", part, detail)
    except (OSError, BadZipFile, KeyError, ET.ParseError, ValueError, TypeError) as exc:
        issue("errors", "invalid_workbook_package", "workbook", str(exc))
    report["passed"] = not report["errors"]
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--palette", help="Comma-separated #RRGGBB values")
    parser.add_argument("--metadata-mode", choices=("chart", "manual-group"), default="chart",
                        help="chart requires internal metadata; manual-group requires a manual grouped-copy check")
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error("Output already exists; choose a new versioned filename")
    try:
        palette = args.palette.split(",") if args.palette else None
        report = validate_workbook(args.input, palette, args.metadata_mode)
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(report, stream, ensure_ascii=False, indent=2)
            stream.write("\n")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"charts={report['counts']['charts']} errors={len(report['errors'])} warnings={len(report['warnings'])}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
