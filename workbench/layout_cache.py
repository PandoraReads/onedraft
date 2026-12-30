"""Content-addressed browser previews. Offline rendering keeps its own assets."""

from collections import Counter
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path
from threading import Lock, RLock, Timer
import hashlib
import json
import os
import re
import shutil
import tempfile
import time


MOTION = Path(__file__).resolve().parents[1] / "motion"
SHARED = MOTION / "templates/_shared"
VENDOR = MOTION / "vendor"
LIMIT = 1 << 30
TARGET = 800 << 20
_KEY = re.compile("[a-f0-9]{64}")
_LOCKS = tuple(Lock() for _ in range(64))
_guard = RLock()
_busy = Counter()
_hits = Counter()
_builds = Counter()
_scheduled = set()


def _digest(value):
    return hashlib.sha256(value).hexdigest()


@lru_cache(maxsize=4096)
def _fingerprint(path, stamp, size, changed):
    return _digest(path.read_bytes())


def fingerprint(path):
    st = path.stat()
    return _fingerprint(path, st.st_mtime_ns, st.st_size, st.st_ctime_ns)


def _hash(value):
    return _digest(
        json.dumps(
            value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
        ).encode()
    )


def _versions(files):
    return [(p.name, fingerprint(p)) for p in files if p.is_file()]


@lru_cache(maxsize=1)
def _fonts_version(stamp):
    return _hash(_versions(sorted((VENDOR / "fonts").rglob("*"))))


def assets_version():
    fonts = VENDOR / "fonts"
    # Font bundles ship with the application. Avoid scanning 197 files per card.
    return _hash(
        [
            _fonts_version((fonts.stat().st_mtime_ns, (fonts / "files").stat().st_mtime_ns)),
            _versions([VENDOR / "gsap.min.js", SHARED / "ink.js", SHARED / "base.css"]),
        ]
    )[:24]


def asset_path(path):
    match = re.fullmatch(
        r"/layout-assets/([a-f0-9]{24})/(gsap\.min\.js|ink\.js|base\.css|"
        r"fonts/[\w-]+\.css|fonts/files/[\w.-]+\.woff2)",
        path,
    )
    if not match or match[1] != assets_version():
        return None
    base = SHARED if match[2] in ("ink.js", "base.css") else VENDOR
    file = base / match[2]
    return file if file.is_file() and file.resolve().is_relative_to(base.resolve()) else None


@lru_cache(maxsize=1)
def _renderer_version():
    tools = MOTION / "tools"
    return _hash(_versions([tools / "render_motion.py", *sorted(tools.glob("_gen*.py"))]))


def key_for(tdir, css, aspect, data, wrapper, extras):
    files = [tdir / "template.html", tdir / "meta.json", tdir / "runtime.js", css, *sorted(SHARED.glob("*"))]
    return _hash(
        [
            tdir.name,
            tdir.parent.resolve() == (MOTION / "templates").resolve(),
            css.name,
            aspect,
            data,
            wrapper,
            assets_version(),
            _renderer_version(),
            _versions(files),
            [(f.relative_to(tdir).as_posix(), fingerprint(f)) for f in extras],
        ]
    )


def validate_name(name):
    if not isinstance(name, str) or not re.fullmatch(r"[\w-]{1,160}", name) or name.startswith("_"):
        raise ValueError("无效版式名称")
    return name


def parameters(tdir, body):
    aspect = body.get("aspect", "16x9")
    if aspect not in ("16x9", "9x16", "3x4"):
        raise ValueError("无效画幅")
    data = body.get("data")
    if data is None:
        directory = tdir / "examples"
        examples = {
            p.stem: p
            for p in sorted(directory.glob("*.json"))
            if p.is_file() and not p.is_symlink() and not directory.is_symlink()
        }
        example = body.get("example") or next(iter(examples), "")
        if not isinstance(example, str) or (example and example not in examples):
            raise ValueError("无效示例")
        data = json.loads(examples[example].read_text(encoding="utf-8")) if example else {}
    if not isinstance(data, dict):
        raise ValueError("版式数据应为对象")
    return aspect, data


def _store(base):
    root = base / "v2"
    if base.is_symlink() or root.is_symlink():
        raise ValueError("预览目录无效")
    return root


@contextmanager
def protected(folder):
    with _guard:
        _busy[folder] += 1
    try:
        yield
    finally:
        with _guard:
            _busy[folder] -= 1
            if not _busy[folder]:
                del _busy[folder]


def _manifest(folder):
    try:
        file = folder / ".layout.json"
        if folder.is_symlink() or file.is_symlink():
            return None
        row = json.loads(file.read_text(encoding="utf-8"))
        if (
            row["key"] == folder.name
            and isinstance(row["files"], dict)
            and row["duration"] > 0
            and all(type(n) is int and n >= 0 for n in row["files"].values())
        ):
            return row
    except (KeyError, TypeError, ValueError, OSError):
        pass
    return None


def _intact(folder, row):
    try:
        return {"index.html", "style.css", "vars.js"} <= row["files"].keys() and all(
            not Path(name).is_absolute()
            and ".." not in Path(name).parts
            and not (folder / name).is_symlink()
            and (folder / name).stat().st_size == n
            for name, n in row["files"].items()
        )
    except OSError:
        return False


def _owned(folder, row):
    allowed = set(row["files"]) | {".layout.json", "cover.webp"}
    parents = {p.as_posix() for name in allowed for p in Path(name).parents}
    return all(
        not f.is_symlink() and f.relative_to(folder).as_posix() in (parents if f.is_dir() else allowed)
        for f in folder.rglob("*")
    )


def _index(base):
    root = _store(base)
    if not root.is_dir():
        return {}

    def entry(folder, row):
        cover = folder / "cover.webp"
        return (
            folder.stat().st_mtime,
            sum(row["files"].values())
            + (folder / ".layout.json").stat().st_size
            + (cover.stat().st_size if cover.is_file() else 0),
        )

    return {
        folder: entry(folder, row)
        for folder in root.iterdir()
        if _KEY.fullmatch(folder.name) and (row := _manifest(folder))
    }


@lru_cache(maxsize=8)
def _sizes(base):
    return _index(base)


def _deferred_trim(base):
    with _guard:
        _scheduled.discard(base)
        trim(base)


def record(base, folder, row):
    size = sum(row["files"].values()) + (folder / ".layout.json").stat().st_size
    cover = folder / "cover.webp"
    with _guard:
        sizes = _sizes(base)
        sizes[folder] = (time.time(), size + (cover.stat().st_size if cover.is_file() else 0))
        if sum(n for _, n in sizes.values()) > LIMIT:
            trim(base)
            # Entries still inside the protection window need a second pass after a burst.
            if sum(n for _, n in sizes.values()) > LIMIT and base not in _scheduled:
                _scheduled.add(base)
                timer = Timer(65, _deferred_trim, args=(base,))
                timer.daemon = True
                timer.start()


def trim(base, limit=LIMIT, target=TARGET, grace=60):
    """Only evict complete managed entries. Never touch legacy or project caches."""
    with _guard:
        _store(base)
        sizes = _sizes(base)
        total = sum(n for _, n in sizes.values())
        if total <= limit:
            return
        for folder, (used, n) in sorted(sizes.items(), key=lambda pair: pair[1][0]):
            if total <= target:
                break
            if folder in _busy or time.time() - used < grace:
                continue
            row = _manifest(folder)
            if row and _owned(folder, row):
                try:
                    shutil.rmtree(folder)
                except OSError:
                    continue
            elif folder.exists():
                continue
            del sizes[folder]
            total -= n


def stats(base, legacy=False):
    with _guard:
        sizes = _sizes(base)
        result = {
            "count": len(sizes),
            "bytes": sum(n for _, n in sizes.values()),
            "limit": LIMIT,
            "hits": _hits[base],
            "builds": _builds[base],
        }
    if legacy:
        return {
            **result,
            "legacy": sum(
                1
                for f in base.iterdir()
                if not f.is_symlink()
                and re.fullmatch(r"[\w-]+_[0-9a-f]{12}", f.name)
                and (f / "index.html").is_file()
            )
            if base.is_dir()
            else 0,
        }
    return result


def get_page(base, tdir, css, aspect, data, wrapper, extras, builder):
    key = key_for(tdir, css, aspect, data, wrapper, extras)
    root = _store(base)
    folder = root / key
    url = f"/files/_work/preview/v2/{key}/index.html"
    with protected(folder), _LOCKS[int(key[:4], 16) % len(_LOCKS)]:
        row = _manifest(folder)
        if row and _intact(folder, row):
            with _guard:
                _hits[base] += 1
                sizes = _sizes(base)
                if folder in sizes:
                    sizes[folder] = (time.time(), sizes[folder][1])
            if time.time() - folder.stat().st_mtime > 60:
                os.utime(folder, None)
            return url, row["duration"]
        if folder.exists():
            if not row or not _owned(folder, row):
                raise ValueError("缓存目录有未知文件，已保留")
            shutil.rmtree(folder)
        root.mkdir(exist_ok=True, parents=True)
        temp = Path(tempfile.mkdtemp(dir=root, prefix=".build-"))
        try:
            idx, duration, _ = builder(
                tdir, str(css), aspect, data, temp, asset_prefix=f"/layout-assets/{assets_version()}/"
            )
            html = idx.read_text(encoding="utf-8")
            idx.write_text(html.replace("</body>", wrapper + "</body>"), encoding="utf-8")
            files = {
                p.relative_to(temp).as_posix(): p.stat().st_size for p in temp.rglob("*") if p.is_file()
            }
            row = {"key": key, "duration": duration, "files": files}
            (temp / ".layout.json").write_text(json.dumps(row), encoding="utf-8")
            temp.rename(folder)
            with _guard:
                _builds[base] += 1
            record(base, folder, row)
            return url, duration
        finally:
            if temp.exists():
                shutil.rmtree(temp)
