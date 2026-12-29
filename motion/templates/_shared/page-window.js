// Each clip seeks into the same paused page. Time spent away from the page is excluded.
(() => {
  const native = window.__timelines.root.pause(0);
  const start = Number(window.__OC_VARS._page_start || 0);
  const length = __SHOT_DURATION__;
  const state = {time:start};
  const sync = () => native.time(state.time, false);
  document.getElementById('root').dataset.duration = String(length);
  sync();
  const windowed = gsap.timeline({paused:true});
  windowed.to(state,{time:start+length,ease:'none',duration:length,onUpdate:sync},0);
  window.__timelines.root = windowed;
})();
