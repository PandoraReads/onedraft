"""Portable source for bundled motion layouts, built with the shipped example."""

from io import BytesIO
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory
from urllib.parse import urlencode
from zipfile import ZIP_DEFLATED, ZipFile

import layout_cache as LC

MOTION = LC.MOTION
PLAYBACK = """
<style>
html,body{margin:0;overflow:hidden;background:#f5f3ef}
#root{transform-origin:0 0}
</style>
<script>
addEventListener('load',async()=>{
  const root=document.getElementById('root');
  const fit=()=>{
    const scale=Math.min(innerWidth/root.offsetWidth,innerHeight/root.offsetHeight);
    root.style.transform='scale('+scale+')';
    root.style.marginLeft=(innerWidth-root.offsetWidth*scale)/2+'px';
    root.style.marginTop=(innerHeight-root.offsetHeight*scale)/2+'px';
  };
  fit();
  addEventListener('resize',fit);
  await document.fonts.ready;
  const timeline=window.__timelines.root;
  timeline.eventCallback('onComplete',()=>setTimeout(()=>timeline.restart(),1000));
  timeline.play(0);
});
</script>
"""
OFFLINE_POLICY = (
    '<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; '
    "script-src 'self' 'unsafe-inline' file:; style-src 'self' 'unsafe-inline' file:; "
    "font-src 'self' file:; img-src 'self' file: data: blob:; "
    'base-uri \'none\'; form-action \'none\'">'
)
README = """# OneDraft 动效源码

将 ZIP 完整解压，在浏览器双击 `index.html`。页面使用模板自带的示例数据循环播放。

- `template.html` 是原始版式，`index.html` 是已经组装的离线页面。
- `style.css` 是选中的主题，`vars.js` 为离线示例提供参数。
- `examples/demo.json` 是示例原始数据，`manifest.json` 记录画幅、版本、时长和依赖。
- `source/` 收录组装用的运行时源码。用 OneDraft 的渲染工具可重新组装原始模板。
- 依赖许可和署名保存在 `THIRD_PARTY.md`、字体目录、库文件及相应源码目录。
"""


class Changed(ValueError):
    pass


def _file(path, root):
    if (path.is_symlink() or not path.resolve().is_relative_to(root.resolve()) or not path.is_file()):
        raise ValueError("源码依赖缺失或路径无效")
    return path


def _licenses(directory):
    return sorted(p for p in directory.rglob("*") if p.is_file() and
                  (p.name.upper().startswith(("LICENSE", "NOTICE", "COPYING")) or "licenses" in p.parts))


def attributions(tdir, template):
    """Include the runtime notices in both downloadable formats."""
    files = {}
    for marker, package in (
        ("<!--OD_REMOCN_NATIVE-->", "remocn-native"),
        ("<!--OD_REMOCN_NATIVE-->", "ported-scenes"),
        ("<!--OD_EFFECTS_NATIVE-->", "effects-native"),
        ("<!--OD_VIZ_GALLERY-->", "viz-gallery"),
    ):
        if marker in template:
            directory = MOTION / "third-party" / package
            for path in _licenses(directory):
                files[f"third-party/{package}/{path.relative_to(directory).as_posix()}"] = path
            if (directory / "README.md").is_file():
                files[f"third-party/{package}/README.md"] = directory / "README.md"
    if tdir.name.startswith("effects-"):
        license_path = MOTION / "third-party/effects/LICENSE"
        files["third-party/effects/LICENSE"] = license_path
    return files


def _integration_files(tdir, template):
    shared = LC.SHARED
    files = {"source/shared/movement.js": shared / "movement.js"}
    for marker, names in (
        ("<!--OD_BOARD-->", ("lesson.html", "page-window.js", "shot-cues.js")),
        ("<!--OD_EFFECTS_NATIVE-->", ("effects-native.js",)),
        ("<!--OD_VIZ_GALLERY-->", ("viz-gallery.js",)),
    ):
        if marker in template:
            files.update({f"source/shared/{name}": shared / name for name in names})
    if tdir.name in ("timeline", "evidence-timeline", "workflow-flow", "phrase-gloss", "compare-card"):
        for name in ("shot-cues.js", "object-events.js"):
            files[f"source/shared/{name}"] = shared / name
    files.update(attributions(tdir, template))
    if "<!--OD_REMOCN_NATIVE-->" in template:
        files["runtime.js"] = tdir / "runtime.js"
    return files


def _plan(P, resolve_template, name, style, aspect):
    LC.validate_name(name)
    tdir = resolve_template(name)
    if tdir.is_symlink() or tdir.resolve().parent != (MOTION / "templates").resolve():
        raise ValueError("此版式不在内置源码导出范围")
    meta = tdir / "meta.json"
    if (meta.exists() or meta.is_symlink()) and json.loads(_file(meta, tdir).read_text(encoding="utf-8")).get("uploaded_at"):
        raise ValueError("上传版式暂不能从这里导出源码")
    styles = MOTION / "styles"
    style = LC.validate_name(style or "neo-brutal")
    if not P.available_style(style):
        raise ValueError("主题不存在")
    css = _file(styles / (style + ".css"), styles)
    aspect, data = LC.parameters(tdir, {"aspect": aspect})
    template = _file(tdir / "template.html", tdir)
    files = {
        "template.html": template,
        **{f.name: f for f in (meta, tdir / "meta.yaml") if f.exists()},
        "THIRD_PARTY.md": MOTION / "THIRD_PARTY.md",
        **_integration_files(tdir, template.read_text(encoding="utf-8")),
    }
    for path in files.values():
        _file(path, MOTION)
    version = LC.key_for(tdir, css, aspect, data, [
        "motion-source-v1", PLAYBACK, OFFLINE_POLICY, README,
        [(name, LC.fingerprint(path)) for name, path in sorted(files.items())],
    ], ())
    return tdir, css, data, files, version


def describe(P, resolve_template, name, style, aspect):
    try:
        *_, version = _plan(P, resolve_template, name, style, aspect)
    except (KeyError, ValueError, OSError) as error:
        return {"unavailable": str(error)}
    return {"version": version, "url": "/api/motion-export?" + urlencode({
        "layout": name, "style": style, "aspect": aspect, "version": version,
    })}


def _json(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def archive(P, resolve_template, build_page, name, style, aspect, requested_version):
    tdir, css, data, files, version = _plan(P, resolve_template, name, style, aspect)
    if requested_version and requested_version != version:
        raise Changed("此采用记录对应的源码版本已变更，请从动效详情导出当前版本")
    output = BytesIO()
    with TemporaryDirectory(prefix="onedraft-motion-source-") as directory:
        root = Path(directory)
        page, duration, size = build_page(tdir, css, aspect, data, root)
        html = page.read_text(encoding="utf-8")
        html = re.sub(r"<head\b[^>]*>", lambda match: match[0] + OFFLINE_POLICY, html, count=1, flags=re.I)
        html = html.replace("</body>", PLAYBACK + "</body>", 1)
        generated = {f: root / f for f in ("vars.js", "style.css", "gsap.min.js", "base.css", "ink.js")}
        fonts = root / "fonts"
        for path in fonts.rglob("*"):
            if path.is_file() and path.suffix in (".woff2", ".css", ".txt"):
                generated[path.relative_to(root).as_posix()] = path
        with ZipFile(output, "w", compression=ZIP_DEFLATED, compresslevel=3) as zipped:
            zipped.writestr("index.html", html)
            zipped.writestr("examples/demo.json", _json(data))
            zipped.writestr("README.md", README)
            zipped.writestr("manifest.json", _json({
                "format": 1, "version": version, "layout": name, "style": css.stem, "aspect": aspect,
                "size": size, "duration": duration, "entry": "index.html", "example": "examples/demo.json",
                "files": sorted(["index.html", "examples/demo.json", "README.md", "manifest.json", *files, *generated]),
            }))
            for label, path in {**files, **generated}.items():
                zipped.write(path, label)
        if _plan(P, resolve_template, name, style, aspect)[-1] != version:
            raise Changed("导出过程中源码发生变化，请重试")
    return output.getvalue(), f"onedraft-motion-{name}-{css.stem}-{aspect}.zip"
