"""Group consecutive narration lines only while the same visual can remain on screen."""
from itertools import accumulate, groupby

STANDALONE = {"brand-outro", "chapter-bar", "vertical-frame", "screen-annotate", "color-wipe"}


BUILD = {"numbered-list": ("items", 6), "boil-list": ("items", 6), "brick-stack": ("blocks", 7)}


def with_chapters(lines):
    """Only the first line of a chapter carries its number in a confirmed voice script."""
    chapters = accumulate((l.get("chapter") for l in lines), lambda prev, current: current or prev)
    return [{**line, "chapter": chapter} for line, chapter in zip(lines, chapters)]


def _same_page(previous, current):
    if previous == current:
        return True
    name = current.get("layout")
    if previous.get("layout") != name or name not in BUILD:
        return False
    key, limit = BUILD[name]
    before, after = previous["data"].get(key), current["data"].get(key)
    if (name == "numbered-list" and isinstance(before, list) and 0 < len(before) <= limit
            and before == after and previous["data"].get("highlight") != current["data"].get("highlight")):
        def without_focus(visual):
            return {**visual, "data": {k: v for k, v in visual["data"].items() if k != "highlight"}}
        return without_focus(previous) == without_focus(current) and all(
            str(v["data"].get("highlight", 0)) in {str(i) for i in range(len(before) + 1)}
            for v in (previous, current))
    return (isinstance(before, list) and isinstance(after, list)
            and 0 < len(before) < len(after) <= limit and after[:len(before)] == before
            and {**previous, "data": {**previous["data"], key: after}} == current)


def layout_runs(script, aligned=None):
    """Only new scripts opt into one entrance per shot. Unaligned rows break a run."""
    design = script.get("edit_design") or {}
    if not isinstance(design, dict) or design.get("hold_layouts") is not True or script.get("style_rotate"):
        return {}
    protected = set(design.get("plain_lines") or []) | {design.get("key_line")}
    lines = with_chapters(script.get("lines") or [])

    def eligible(line):
        visual = line.get("visual") or {}
        lid = line.get("id")
        return (lid not in protected and not line.get("screen_need") and not line.get("transition")
                and visual.get("type") == "layout" and isinstance(visual.get("data"), dict)
                and visual["data"] and visual.get("layout")
                and visual["layout"] not in STANDALONE and not visual.get("title")
                and (aligned is None or (lid in aligned and aligned[lid]["span_end"] > aligned[lid]["start"])))

    def follows(a, b):
        if not eligible(a) or not eligible(b) or a.get("chapter") != b.get("chapter"):
            return False
        if aligned is not None:
            left, right = aligned[a["id"]], aligned[b["id"]]
            if left["start"] >= right["start"] or abs(left["span_end"] - right["start"]) > .1:
                return False
        return _same_page(a["visual"], b["visual"])

    starts = [0] + [i for i in range(1, len(lines)) if not follows(lines[i-1], lines[i])]
    return {lines[a]["id"]: tuple(l["id"] for l in lines[a:b])
            for a, b in zip(starts, starts[1:] + [len(lines)]) if b - a > 1}


def shot_data(ids, by_id, aligned):
    """Lay out the final page once. Reveal each addition on its actual narration beat."""
    last = by_id[ids[-1]]["visual"]
    data = last["data"]
    start = aligned[ids[0]]["start"]
    seconds = round(aligned[ids[-1]]["span_end"] - start, 3)
    result = {**data, "_shot_seconds": seconds}
    name = last["layout"]
    if name not in BUILD or all(by_id[lid]["visual"] == last for lid in ids):
        return result
    key = BUILD[name][0]
    lead = {"numbered-list": 1.3, "boil-list": .6, "brick-stack": .5}[name]
    times = []
    for lid in ids:
        n = len(by_id[lid]["visual"]["data"][key]) - len(times)
        span = aligned[lid]
        length = span["span_end"] - span["start"]
        delay = min(lead, max(0, length - .8) / max(1, n)) if lid == ids[0] else 0
        step = min(.65, max(0, length - delay - .7) / max(1, n - 1))
        times = times + [round(span["start"] - start + delay + j * step, 3) for j in range(n)]
    if name == "numbered-list":
        def focus(lid):
            value = str(by_id[lid]["visual"]["data"].get("highlight", 0))
            return int(value) if value in ("1", "2", "3", "4", "5", "6") else 0
        focuses = [(round(aligned[lid]["start"] - start, 3), focus(lid)) for lid in ids]
        if len({index for _, index in focuses}) > 1:
            changes = [[at, index] for i, (at, index) in enumerate(focuses) if not i or index != focuses[i-1][1]]
            return {**result, "_item_times": times, "_focus_times": changes}
    return {**result, "_item_times": times}


def suggested_shots(lines, decisions):
    """The model references each shot by its opening ID. Ignore stale or disjoint references."""
    def key(pair):
        index, line = pair
        item = decisions.get(line["id"], {})
        anchor = item.get("shot")
        if (not isinstance(anchor, str) or not anchor or line.get("screen_need")
                or item.get("suit") != "layout" or line.get("transition")):
            return index, line["id"]
        return (line.get("chapter"), anchor, line.get("intent_section"))

    for _, group in groupby(enumerate(with_chapters(lines)), key):
        shot = tuple(line for _, line in group)
        first = shot[0]["id"]
        if first == decisions.get(first, {}).get("shot"):
            yield shot
        else:
            yield from ((line,) for line in shot)
