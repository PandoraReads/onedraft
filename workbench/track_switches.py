"""Per-project switches. Keep authored tracks intact, filter only generated output."""

MOTION = frozenset(f"motion:{n}" for n in range(1, 5))
DIRECTOR = MOTION | {"materials", "screen_shots", "aroll_shots", "pfx", "camfx", "cam",
                     "kw", "cap", "cap2", "sfx", "main", "bgcard", "aud"}
FOOTAGE = MOTION | {"video", "original", "cap", "aud"}


def changed(project, body, plan=None):
    """Only one validated switch can be changed in a request."""
    key, enabled = body.get("track"), body.get("enabled")
    field = "track_mutes" if plan is None else "footage_mutes"
    allowed = DIRECTOR if plan is None else FOOTAGE | {"sound:" + s["id"] for s in plan.get("sounds", [])}
    if not isinstance(key, str) or key not in allowed or type(enabled) is not bool:
        raise ValueError("请检查轨道和开关状态")
    before = set(project.get(field, []))
    after = before - {key} if enabled else before | {key}
    if before == after:
        return project
    if after:
        return {**project, field: sorted(after)}
    return {k: v for k, v in project.items() if k != field}


def hidden_clips(p, doc):
    """An annotation may only appear together with its target."""
    off = set(p.get("track_mutes", []))
    hidden = {c["id"] for lane in ("materials", "screen_shots", "aroll_shots")
              for c in doc.get(lane, []) if lane in off or
              (lane == "aroll_shots" and "main" in off and not c.get("source"))}
    targets = hidden | ({"aroll", "screen"} if "main" in off else set())
    return hidden | {c["id"] for c in doc.get("motion_shots", [])
                     if f"motion:{c.get('layer', 1)}" in off or c.get("target") in targets}


def output(p, timeline):
    """Apply switches after package defaults, title effects and translations."""
    off = set(p.get("track_mutes", []))
    if not off:
        return timeline
    remove = {"cap": "captions", "cap2": "captions_bi", "pfx": "effects", "aud": "bgm"}
    omit = {v for k, v in remove.items() if k in off}
    if "sfx" in off:
        omit |= {"sfx", "sfx_auto"}
    tl = {k: v for k, v in timeline.items() if k not in omit}
    if "kw" in off:
        tl["titles"] = [t for t in tl.get("titles", []) if not t.get("kw")]
        if tl.get("captions"):
            tl["captions"] = {**tl["captions"], "keyword_list": []}

    base = timeline["aroll"]
    speech_only = p.get("mode") == "tts"
    hide = "main" in off and not speech_only
    mute = "aud" in off or ("main" in off and speech_only)
    camera = bool(base.get("pip_src"))
    no_pip = ("cam" in off) if camera else ("aroll_shots" in off or hide)
    main = {**base, **({"hide_video": True} if hide else {}),
            **({"volume": 0, "audio_prep": None} if mute else {}),
            **({"camera_spans": []} if "camfx" in off or hide else {})}
    if no_pip:
        main = {k: v for k, v in main.items() if k not in ("pip_src", "pip_spans")}
    return {**tl, "aroll": main, "track_mutes": sorted(off)}


def footage_times(project, times):
    """Mute source audio separately from independently positioned sounds."""
    off = set(project.get("footage_mutes", []))
    clips = [{**c, "volume": 0} if "original" in off else c for c in times["clips"]]
    sounds = [s for s in times["sounds"] if "aud" not in off and "sound:" + s["id"] not in off]
    return {**times, "clips": clips, "sounds": sounds}
