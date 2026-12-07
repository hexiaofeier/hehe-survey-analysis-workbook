"""Plan chart presentation without changing confirmed statistics (standard library).

CLI: python chart_layout.py --input plan.json --output layout.json
Input: {"charts": [{"id": "Q1", "category_count": 20,
        "series_names": ["甲", "乙"], "ordered_names": ["甲", "乙"]}]}
Optional chart keys: rating, palette, neutral_names, not_applicable_names,
values (series x categories), is_screening, bases. Pixel settings may be set
globally or per chart. ordered_names is the complete fixed order WITHIN ONE
DIMENSION, reused across the workbook. For rating=True, supply 2--11 semantic
levels from positive to negative; codes never imply direction. Explicit neutral
levels use blue-grey; not-applicable responses use a separate light grey.
The caller applies segments to every category/value/label in the same order;
this module neither selects categories nor writes charts or statistics.
"""

import argparse
import json
import math
import re
import warnings
from numbers import Real
from pathlib import Path

PALETTE = ("#244C66", "#B73F42", "#8FA27E", "#CBB580", "#8AA6B8")
RATING_PALETTE = (PALETTE[0], PALETTE[2], PALETTE[4], PALETTE[3], PALETTE[1])
NOT_APPLICABLE_COLOR = "#D9D9D9"


def plan_categories(category_count, series_count, width_px=1000,
                    max_height_px=560, row_px=22, overhead_px=160):
    """Return ordered, contiguous [start, stop) ranges, without dropping data.

    Each category needs series_count * row_px + 12 pixels. Width is recorded
    by the caller; label wrapping and actual PPT readability need visual review.
    If even one category exceeds the height, return singleton segments and warn
    that the caller must split series too, keeping common scales and all data.
    """
    for name, value, minimum in (("category_count", category_count, 0),
                                 ("series_count", series_count, 1),
                                 ("width_px", width_px, 1),
                                 ("max_height_px", max_height_px, 1),
                                 ("row_px", row_px, 1),
                                 ("overhead_px", overhead_px, 0)):
        if type(value) is not int or value < minimum:
            raise ValueError(f"{name} must be an integer >= {minimum}")
    if category_count == 0:
        return []
    row_height = series_count * row_px + 12
    capacity = (max_height_px - overhead_px) // row_height
    if capacity < 1:
        warnings.warn("One category exceeds max_height_px; split series as well, "
                      "preserving every category and series.", UserWarning, stacklevel=2)
    capacity = max(1, capacity)
    return [(start, min(start + capacity, category_count))
            for start in range(0, category_count, capacity)]


def _gradient(anchors, count):
    """Sample a non-cycling RGB ramp, preserving its semantic end colours."""
    if count == 1:
        return [anchors[0]]
    colors = []
    for i in range(count):
        position = i * (len(anchors) - 1) / (count - 1)
        left = min(int(position), len(anchors) - 2)
        fraction = position - left
        a, b = anchors[left], anchors[left + 1]
        channels = [round(int(a[j:j + 2], 16) * (1 - fraction)
                          + int(b[j:j + 2], 16) * fraction) for j in (1, 3, 5)]
        colors.append("#" + "".join(f"{channel:02X}" for channel in channels))
    return colors


def series_color(name, ordered_names, rating=False, palette=None, *,
                 neutral_names=None, not_applicable_names=None):
    """Return a stable color from a dimension's full ordered group names.

    For rating=True, ordered_names contains 2--11 semantic levels from positive
    to negative, irrespective of numeric codes or actual display order. Five
    levels retain the original colours. neutral_names identifies any neutral
    levels explicitly; not_applicable_names is excluded from the scale, whether
    it occurs in ordered_names or only in series_names. An explicit palette
    covers ordered_names and takes precedence over the default rating ramp.
    """
    names = list(ordered_names)
    neutral = list(neutral_names or [])
    unavailable = list(not_applicable_names or [])
    if not names or len(set(names)) != len(names):
        raise ValueError("ordered_names must be non-empty and unique")
    if len(set(neutral)) != len(neutral) or len(set(unavailable)) != len(unavailable):
        raise ValueError("neutral_names and not_applicable_names must be unique")
    if set(neutral) & set(unavailable) or not set(neutral) <= set(names):
        raise ValueError("Neutral levels must occur in ordered_names and cannot be not-applicable")
    if not rating and (neutral or unavailable):
        raise ValueError("Semantic rating roles require rating=True")
    if name not in names and name not in unavailable:
        raise ValueError("ordered_names must contain name, unless explicitly not-applicable")
    levels = [level for level in names if level not in unavailable] if rating else names
    if rating and not 2 <= len(levels) <= 11:
        raise ValueError("rating requires 2--11 levels ordered positive to negative")
    if palette is not None:
        colors = list(palette)
        if len(colors) < len(names):
            raise ValueError("Provide an explicit palette covering all groups in this dimension")
        if any(not isinstance(c, str) or not re.fullmatch(r"#[0-9A-Fa-f]{6}", c) for c in colors):
            raise ValueError("palette colors must use #RRGGBB")
        if name in unavailable:
            return NOT_APPLICABLE_COLOR
        return colors[names.index(name)].upper()
    if rating:
        if name in unavailable:
            return NOT_APPLICABLE_COLOR
        if neutral:
            indices = [levels.index(level) for level in neutral]
            start, stop = min(indices), max(indices) + 1
            if indices != list(range(start, stop)):
                raise ValueError("neutral_names must follow the scale order and form one contiguous block")
            colors = (_gradient(RATING_PALETTE[:2], start)
                      if start else [])
            colors += [RATING_PALETTE[2]] * (stop - start)
            negative_count = len(levels) - stop
            colors += (_gradient(RATING_PALETTE[3:], negative_count)
                       if negative_count > 1 else [RATING_PALETTE[-1]] * negative_count)
        else:
            colors = _gradient(RATING_PALETTE, len(levels))
        return colors[levels.index(name)].upper()
    colors = list(PALETTE)
    if len(colors) < len(names):
        raise ValueError("Provide an explicit palette covering all groups in this dimension")
    return colors[names.index(name)].upper()


def constant_screening(values, is_screening, bases):
    """True only for a confirmed screener with one exact 100% category per group.

    Values are unrounded ratios, series x categories; bases correspond to series.
    Missing values, boolean values and unavailable/zero bases never qualify.
    This only suppresses a redundant chart: retain its result table and reason.
    """
    def numeric(value):
        return isinstance(value, Real) and not isinstance(value, bool) and math.isfinite(value)

    if is_screening is not True or not values or bases is None or len(values) != len(bases):
        return False
    return all(isinstance(row, (list, tuple)) and len(row) == 1
               and numeric(row[0]) and row[0] == 1
               and numeric(base) and base > 0
               for row, base in zip(values, bases))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args(argv)
    if args.output.exists():
        parser.error("Output already exists; choose a new versioned filename")
    try:
        source = json.loads(args.input.read_text(encoding="utf-8-sig"))
        output = {"charts": [], "actual_palette": []}
        for chart in source["charts"]:
            names = chart["series_names"]
            order = chart.get("ordered_names", source.get("ordered_names", names))
            settings = {key: chart.get(key, source.get(key, default)) for key, default in
                        (("width_px", 1000), ("max_height_px", 560),
                         ("row_px", 22), ("overhead_px", 160))}
            with warnings.catch_warnings(record=True) as messages:
                warnings.simplefilter("always")
                segments = plan_categories(chart["category_count"], len(names), **settings)
            output["charts"].append({
                "id": chart["id"], "segments": segments,
                "series_colors": {name: series_color(name, order, chart.get("rating", False),
                                                     chart.get("palette", source.get("palette")),
                                                     neutral_names=chart.get("neutral_names", source.get("neutral_names")),
                                                     not_applicable_names=chart.get("not_applicable_names", source.get("not_applicable_names")))
                                  for name in names},
                "omit_constant_screening_chart": constant_screening(
                    chart.get("values"), chart.get("is_screening"), chart.get("bases")),
                "warnings": [str(message.message) for message in messages],
            })
            for color in output["charts"][-1]["series_colors"].values():
                if color not in output["actual_palette"]:
                    output["actual_palette"].append(color)
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(output, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
