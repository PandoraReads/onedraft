// Re-time the native entrance tweens. The original GSAP timeline stays paused between cues.
(() => {
  const native = window.__timelines.root.pause(0);
  const cues = JSON.parse(window.__OC_VARS._shot_cues);
  const span = Number(document.getElementById('root').dataset.duration);
  const timeline = gsap.timeline({paused:true});
  const clock = {local:0};
  const sync = () => native.time(clock.local, false);
  const move = (from, to, start, length) => {
    if (length <= 0 || to <= from) return;
    timeline.fromTo(clock, {local:from}, {local:to, ease:'none', duration:length,
      immediateRender:false, onUpdate:sync}, start);
  };
  const first = cues[0];
  move(0, Math.max(0, first[1] - .002), 0, Math.min(first[0], first[1]));
  cues.forEach(([at, src], i) => {
    const [until, limit] = cues[i+1] || [span, native.duration()];
    const end = Math.min(native.duration(), limit - .002);
    // Hold the completed drawing until the next spoken cue.
    move(src, end, at, Math.min(until-at, end-src));
  });
  timeline.set({}, {}, span);
  window.__timelines.root = timeline;
})();
