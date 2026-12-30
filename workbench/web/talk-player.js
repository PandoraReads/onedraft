// 只使用设备本地的语音。拖动、暂停时从对应文本位置重新朗读。
const TalkPlayer = (() => {
  function voiceFor(text) {
    const english = !/[\u3400-\u9fff]/.test(text) && /[a-z]/i.test(text);
    const voices = (window.speechSynthesis?.getVoices() || [])
      .filter(v => v.localService && v.lang.toLowerCase().startsWith(english ? 'en' : 'zh'));
    return voices.find(v => v.name.includes(english ? 'Samantha' : 'Tingting'))
      || voices.find(v => (english ? /^en[-_]US/i : /^zh[-_]CN/i).test(v.lang)) || voices[0];
  }

  // 按短语切换字幕，避免一次把整段例句挤在画面底部。
  function captions(text) {
    const parts = text.match(/[^，。！？；、,!?;\n]+[，。！？；、,!?;]?/gu) || [];
    return parts.flatMap(phrase => {
      const tokens = phrase.match(/[a-z0-9'’-]+\s*|./giu) || [];
      return tokens.reduce((rows, token) => {
        const last = rows.at(-1) || '';
        const width = s => s.replace(/[\x00-\x7F]/g, '.').replace(/[^\x00-\x7F]/g, '..').length;
        return width(last + token) > 26 && last ? [...rows, token] : [...rows.slice(0, -1), last + token];
      }, []);
    }).map(s => s.trim()).filter(Boolean);
  }

  function create(box, next) {
    const get = selector => box.querySelector(selector);
    const stage = get('#otStage'), sub = get('.ot-sub'), video = get('video');
    const seek = get('#otSeek'), play = get('#otPlay'), mute = get('#otMute');
    const status = get('#otStatus'), input = get('#otLine');
    const synth = window.speechSynthesis;
    synth?.getVoices();
    let motion, duration, seconds, rows, time = 0, start = 0, frame = 0;
    let running = false, muted = false, utterance = null, fileUrl = '', offset = 0;
    const own = () => Boolean(fileUrl && video.readyState >= 1);
    const fraction = () => seconds ? time / seconds : 0;
    function measure() {
      const line = input.value.trim();
      rows = captions(line);
      const estimate = (line.match(/[a-z0-9]+/gi) || []).length * .38 + line.replace(/[\x00-\x7F]/g,'').length * .215;
      seconds = own() ? Math.max(.01, Math.min(duration, video.duration - offset)) : Math.max(duration, estimate);
    }
    function draw(poster = false) {
      if (!motion) return;
      const progress = Math.min(1, Math.max(0, fraction()));
      motion.pause().seek(duration * (poster ? .74 : progress), false);
      const index = Math.min(rows.length - 1, Math.floor(progress * rows.length));
      sub.textContent = own() ? '' : rows[index] || '';
      seek.value = progress;
      get('#otTime').textContent = time.toFixed(1) + ' / ' + seconds.toFixed(1) + ' s';
    }
    function silence() {
      if (!utterance) return;
      utterance = null;
      synth.cancel();
    }
    function stop() {
      running = false;
      cancelAnimationFrame(frame);
      video.pause();
      silence();
      play.textContent = '播放';
      stage.classList.remove('ot-playing');
    }
    function narrate() {
      const line = input.value.trim();
      if (!line || muted || own()) return;
      const voice = voiceFor(line);
      const silentNote = '未找到可用的本地语音，已切换为字幕预览。';
      if (!voice) { status.textContent = silentNote; return; }
      const words = Array.from(line);
      const from = Math.floor(fraction() * words.length);
      const speech = new SpeechSynthesisUtterance(words.slice(from).join(''));
      speech.voice = voice;
      speech.lang = voice.lang;
      utterance = speech;
      speech.onstart = () => {
        if (utterance === speech) start = performance.now() - time * 1000;
      };
      speech.onend = () => {
        if (utterance !== speech) return;
        utterance = null;
        // 已读完时只保留动效本身剩余的时长。
        if (time >= duration) {
          time = seconds;
          start = performance.now() - seconds * 1000;
        }
      };
      speech.onerror = () => {
        if (utterance !== speech) return;
        utterance = null;
        status.textContent = silentNote;
      };
      synth.speak(speech);
    }
    function tick(now) {
      if (!running) return;
      const elapsed = (now - start) / 1000;
      time = Math.max(0, Math.min(seconds, own() ? video.currentTime - offset : elapsed));
      draw();
      if (time >= seconds - .016 || (own() && video.ended)) {
        // 语速与估算不同时，等朗读结束，避免截断句尾。
        if (!utterance || elapsed > seconds * 1.8 + 3) {
          stop();
          next(own() ? offset + seconds : 0);
          return;
        }
      }
      frame = requestAnimationFrame(tick);
    }
    function run() {
      if (!motion || running) return;
      if (time >= seconds - .03) time = 0;
      running = true;
      stage.classList.add('ot-playing');
      play.textContent = '暂停';
      start = performance.now() - time * 1000;
      if (own()) {
        video.currentTime = offset + time;
        video.play().catch(err => {
          if (running && err.name !== 'AbortError') {
            stop();
            status.textContent = '本地视频无法播放，请换用浏览器支持的 MP4。';
          }
        });
      } else narrate();
      frame = requestAnimationFrame(tick);
    }
    function reset(at = 0) {
      stop();
      offset = at;
      time = 0;
      measure();
      if (own()) video.currentTime = offset;
      draw(true);
    }
    function release() {
      stop();
      if (fileUrl) URL.revokeObjectURL(fileUrl);
      fileUrl = '';
      video.removeAttribute('src');
      video.load();
      get('#otVideoFile').value = '';
      get('#otReset').hidden = true;
      stage.classList.remove('ot-own');
      input.disabled = false;
    }
    function fallback() {
      release();
      reset();
      status.textContent = '无法读取视频，请尝试 H.264 编码的 MP4。';
    }
    video.onloadedmetadata = () => {
      if (!fileUrl) return;
      if (!Number.isFinite(video.duration) || video.duration <= 0) return fallback();
      stage.classList.add('ot-own');
      get('#otReset').hidden = false;
      input.disabled = true;
      status.textContent = '本地视频与原声，按版式时长试排。未转写，隐藏示例字幕。';
      reset();
    };
    video.onerror = () => { if (fileUrl) fallback(); };
    get('#otVideoFile').onchange = event => {
      const file = event.target.files[0];
      if (!file) return;
      if (!file.type.startsWith('video/')) return fallback();
      release();
      fileUrl = URL.createObjectURL(file);
      video.src = fileUrl;
    };
    get('#otReset').onclick = () => {
      release(); reset(); status.textContent = '已恢复示例口播。';
    };
    play.onclick = () => running ? stop() : run();
    get('#otReplay').onclick = () => { reset(offset); run(); };
    mute.onclick = () => {
      muted = !muted;
      mute.textContent = muted ? '取消静音' : '静音';
      video.muted = muted;
      if (muted) silence();
      else if (running) narrate();
    };
    seek.oninput = () => {
      stop();
      time = seconds * seek.valueAsNumber;
      if (own()) video.currentTime = offset + time;
      draw();
    };
    input.oninput = () => reset(offset);
    return {
      snapshot: () => motion ? {offset,time,running} : null,
      dispose:release, stop, own, remaining:at => !own() || video.duration > at + .04,
      prepare() {
        stop();
        motion = null;
        [play, seek, get('#otReplay')].forEach(el => { el.disabled = true; });
      },
      bind(timeline, at, autoplay, nominalDuration, atTime) {
        motion = timeline;
        motion.eventCallback('onComplete', null);
        duration = Math.max(.1, Number(nominalDuration) || timeline.duration());
        reset(at);
        if (Number.isFinite(atTime) && atTime > 0) {
          time = Math.min(atTime,seconds);
          if (own()) video.currentTime = offset + time;
          draw();
        }
        [play, seek, get('#otReplay')].forEach(el => { el.disabled = false; });
        if (autoplay) run();
      }
    };
  }
  return {create, captions};
})();
