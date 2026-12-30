/* =========================================================
   OneDraft · 全页面上下文感知底部悬浮 Agent（position: fixed 一体化浮窗）
   - 支持页面：首页（home）、草稿箱及全屏写稿器（draft）、项目页（project）；
   - 自动锚定当前所在页面、打开的项目/草稿及选中句块，对话历史按页面/条目独立隔离；
   - 支持切换已配置的 AI 模型、预览结构化 Diff 提案、一键应用并支持撤销。
   ========================================================= */
(function () {
  const OP_TAG = {
    cut_edit: ['片段', ''],
    // 项目页操作
    set_camera: ['运镜', ''],
    set_line_text: ['文案', ''],
    set_sfx: ['音效', ''],
    set_aroll_fx: ['特效', ''],
    set_transition: ['转场', ''],
    broll_add: ['B-Roll', 'img'],
    broll_remove: ['口播', ''],
    broll_local: ['本地素材', 'img'],
    broll_ai_image: ['AI 配图', 'img'],
    set_layout: ['版式', ''],
    set_caption: ['字幕', ''], text_fx: ['文字动画', ''], set_title: ['标题', ''],
    set_presenter: ['口播小窗', ''], set_screen: ['录屏', ''], set_sticker: ['贴纸', ''],
    switch_track: ['轨道开关', ''], remove_keyword: ['重点词', ''],
    polish_captions: ['精修字幕', ''],
    bilingual_captions: ['双语字幕', ''],
    update_project: ['项目配置', ''],
    trigger_recut: ['重新剪辑', ''],
    push_jianying: ['推送剪映', 'img'],
    // 草稿页操作
    draft_edit_lines: ['改口播', ''],
    draft_insert_line: ['插一句', ''],
    draft_delete_lines: ['删句子', ''],
    draft_set_titles: ['换标题', ''],
    draft_set_meta: ['草稿信息', ''],
    draft_edit_director: ['改导演稿', ''],
    draft_save_publish: ['写发布文案', ''],
    draft_trigger_ai: ['AI 生成', 'img'],
    // 复盘页操作
    review_add_snapshot: ['补录数据', ''],
    review_add_income: ['补录收益', ''],
    review_fetch_account: ['拉取账号数据', 'img'],
    review_trigger_ai: ['AI 复盘', 'img'],
    review_refresh_auto: ['刷新B站数据', ''],
    // 对标库 / 素材库操作
    library_upsert_item: ['写入素材库', ''],
    library_delete_item: ['删除素材库', ''],
    breakdown_save_report: ['保存拆解报告', 'img'],
    breakdown_trigger_ai: ['AI 拆解', 'img'],
    breakdown_to_topic: ['转选题草稿', ''],
    collect_ingest_link: ['链接入库', 'img'],
    collect_to_library: ['推入对标库', ''],
    collect_to_topic: ['转选题草稿', ''],
    motion_layout_update: ['改动效版式', 'img'],
    // 通用 / 首页操作
    create_project: ['新建项目', ''],
    create_draft: ['新建草稿', ''],
    home_start_flow: ['启动流水线', 'img'],
  };

  const QUICK_PROJECT = [
    { label: '⚡ 给当前句加 1.15x 切近', tpl: (ctx) => ctx ? `给 ${ctx} 加一个 punch_in (1.15x) 切近放大运镜` : '给开场重点句加一个 punch_in (1.15x) 切近放大运镜' },
    { label: '🖼 给当前句 AI 生配图', tpl: (ctx) => ctx ? `用 AI 生图给 ${ctx} 生成一张契合口播内容的 B-Roll 配图` : '帮我挑最需要画面感的一句，用 AI 生图配一张 B-Roll' },
    { label: '✨ 精修全片字幕', tpl: () => '帮我精修一下全片字幕的错别字（不改时间戳）' },
    { label: '🌐 开启英文双语字幕', tpl: () => '请为当前项目开启双语字幕，并把主字幕翻译为英文（English）' },
    { label: '🎯 优化前 3 句节奏', tpl: () => '帮我看一下前 3 句口播，给合适的句子加上运镜变化或 B-Roll 视觉锚点' },
    { label: '🎬 重新剪辑预览', tpl: () => '请触发重新剪辑并重新渲染预览视频（包含版式、B-Roll、时间线和预览）' },
    { label: '➕ 新建项目 / 草稿', fill: '帮我新建一个竖版项目，标题叫：' },
  ];

  const QUICK_FOOTAGE = [
    { label:'下一步怎么剪', fill:'结合当前素材和时间线，告诉我下一步怎么做。' },
    { label:'粗剪怎么选', fill:'我适合用本地粗剪还是 AI 粗剪？还需要先转写或描述画面吗？' },
    { label:'检查节奏', fill:'帮我检查这些片段的节奏，哪些地方适合缩短或留长？' },
    { label:'调整选段', fill:'把选中的片段调整为 ' },
  ];

  const QUICK_DRAFT_OPEN = [
    { label: '🔥 开头改得更有钩子', tpl: () => '帮我把前 2 句开头改得更有钩子、更有冲突感，让人想继续看' },
    { label: '💬 改得更口语自然', tpl: (ctx) => ctx ? `把选中的 ${ctx} 改得更口语、更像面对面聊天` : '帮我检查全文口播，把书面语偏重的句子改得更口语自然' },
    { label: '✂️ 压短冗长句子', tpl: (ctx) => ctx ? `把选中的 ${ctx} 压短一点，意思不变但念起来更干脆` : '帮我把篇幅太长的口播句子压短，念起来不喘气' },
    { label: '🏷 重起 3 个高点击标题', tpl: () => '结合当前口播内容，帮我重新起 3 个更有点击欲的标题并更新备选标题' },
    { label: '🎬 生成 / 重写导演稿', tpl: () => '帮我触发生成当前草稿的导演稿' },
    { label: '➕ 新建草稿', fill: '帮我新建一条竖版选题草稿，选题叫：' },
  ];

  const QUICK_DRAFT_LIST = [
    { label: '📋 盘点草稿箱进度', tpl: () => '帮我看看草稿箱里现在有哪些草稿，哪些最接近可以开拍或进剪辑？' },
    { label: '➕ 新建竖版选题草稿', fill: '帮我新建一条竖版选题草稿，选题叫：' },
    { label: '➕ 新建横版选题草稿', fill: '帮我新建一条横版选题草稿，选题叫：' },
    { label: '🎬 直接新建剪辑项目', fill: '帮我新建一个竖版项目，标题叫：' },
  ];

  const QUICK_HOME = [
    { label: '📊 看下当前视频进度', tpl: () => '帮我总结一下当前首页看板里的视频进度，今天最该优先推进哪一条？' },
    { label: '🚀 写一条新口播草稿', fill: '帮我新建一条竖版选题草稿，选题叫：' },
    { label: '🎬 新建一个剪辑项目', fill: '帮我新建一个竖版项目，标题叫：' },
    { label: '✨ 启动 AI 全自动写稿', fill: '帮我启动一条 AI 写稿流水线，选题是：' },
  ];

  const QUICK_REVIEW = [
    { label: '📈 诊断近期爆款与低谷', tpl: () => '结合当前复盘数据，帮我横向对比最近发过的视频，找出高互动和低播放的关键原因' },
    { label: '📝 对话补录平台数据', fill: '帮我给《》补录小红书数据：播放 ，点赞 ，收藏 ，评论 ，涨粉 ' },
    { label: '💰 补录变现收益', fill: '帮我补录一笔变现收益：平台 ，金额 元，说明 ' },
    { label: '🔄 刷新 B 站最新数据', tpl: () => '请刷新所有 B 站已发布视频的最新公开数据' },
    { label: '🧠 启动单条 AI 深度复盘', fill: '请帮我触发《》的 AI 深度复盘报告' },
    { label: '✨ 按复盘洞察起新选题', tpl: () => '根据最近数据表现最好的题材和开头，给我 3 个下期高潜力选题建议' },
  ];

  const QUICK_COLLECT = [
    { label: '🔍 粘贴文稿拆解并入库', fill: '帮我拆解下面这条爆款视频文稿，生成拆解报告，并把它的开头结构和视频结构存入素材库：\n' },
    { label: '🔗 贴链接入库对标', fill: '帮我把这条链接解析并入库到对标库：' },
    { label: '🧩 新增一条开头结构', fill: '帮我往开头结构库（opening_patterns）新增一条：' },
    { label: '🎬 新增动效版式记录', fill: '帮我往动效库（motion_effects）新增一条动效记录：' },
    { label: '✏️ 修改素材库已有条目', fill: '帮我修改素材库里的 ' },
    { label: '📊 盘点高价值对标选题', tpl: () => '帮我看看当前对标库里有哪些高潜力条目，挑 3 条最值得改编的给出来源和切入点' },
  ];

  const QUICK_MOTION_LAYOUT = [
    { label: '⚡ 调快动画节奏', tpl: () => '帮我把这个动效版式的入场动画节奏调快一点，更有干脆利落的节奏感' },
    { label: '🎨 优化配色与留白', tpl: () => '帮我优化这个动效版式的配色对比度和整体留白排版，让视觉更高级清晰' },
    { label: '🔠 放大主标题字号', tpl: () => '帮我把这个动效版式的主标题字号放大、加粗，让核心信息一眼抓住注意力' },
    { label: '🪟 支持透明底叠加', tpl: () => '帮我检查并优化这个动效版式在 transparent 透明底叠加口播时的可读性（如加半透明卡片底或投影）' },
    { label: '✏️ 修改示例文案', fill: '帮我把这个动效版式的默认预览示例文案改成：' },
  ];

  const S = {
    scope: '',      // 'project' | 'draft' | 'home'
    targetId: '',   // pid / cid / ''
    subTab: '',     // draft sub-tab: 'voice' | 'director' | 'publish'
    scopeKey: '',
    visible: false,
    dockMode: 'capsule', // 'capsule' | 'expanded' | 'corner'
    provider: '',
    providers: [],
    messages: [],
    busy: false,
    applyingId: '',
    selKey: '',
    selBlock: null,
    selBlocks: [],
    pinnedCard: null, // { kind: 'draft'|'breakdown'|'collect', id, title }
    draggingCard: null,
  };

  try {
    const savedDock = localStorage.getItem('od-agent-dock');
    if (savedDock === 'capsule' || savedDock === 'expanded' || savedDock === 'corner') S.dockMode = savedDock;
  } catch (e) {}

  function escHtml(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function notify(msg, isErr) {
    if (typeof toast === 'function') toast(msg, !!isErr);
  }

  function getAppState() {
    try { return typeof state !== 'undefined' ? state : null; } catch (e) { return null; }
  }

  function getWriterState() {
    try { return typeof WRS !== 'undefined' ? WRS : null; } catch (e) { return null; }
  }

  function detectScope() {
    const wrEl = document.getElementById('wrFull');
    const wrs = getWriterState();
    if (wrEl && wrs && wrs.cid) {
      if (S.pinnedCard && S.pinnedCard.kind === 'draft' && S.pinnedCard.id === String(wrs.cid)) {
        S.pinnedCard = null;
      }
      const ids = wrs.sel && wrs.sel.size ? [...wrs.sel] : [];
      const sb = ids.length ? { kind: 'draft_lines', ids } : null;
      return {
        visible: true,
        scope: 'draft',
        targetId: String(wrs.cid),
        subTab: wrs.tab || 'voice',
        selBlock: sb,
        selKey: ids.length ? `draft:${wrs.tab || 'voice'}:${ids.join(',')}` : `draft:${wrs.tab || 'voice'}:`,
      };
    }

    const st = getAppState();
    const desk = document.getElementById('cutDesk');
    if (st?.tab === 'projects' && desk?.dataset.pid && desk.dataset.pid === st.pid) {
      const ids = Footage.selection();
      return {visible:true,scope:'footage',targetId:st.pid,subTab:'',selBlock:{ids},
        selKey:desk.dataset.revision + ':' + ids.join(',')};
    }
    if (!st || (st.tab === 'projects' && desk))
      return { visible: false, scope: '', targetId: '', subTab: '', selBlock: null, selKey: '' };

    // 用户拖拽卡片锁定了目标（草稿 / 对标 / 采集笔记）：优先锚定该卡片
    if (S.pinnedCard && S.pinnedCard.id && st.tab !== 'home') {
      const pc = S.pinnedCard;
      if (pc.kind === 'draft') {
        return {
          visible: true,
          scope: 'draft',
          targetId: String(pc.id),
          subTab: 'pinned',
          selBlock: null,
          selKey: `pinned:draft:${pc.id}`,
        };
      }
      if (pc.kind === 'breakdown' || pc.kind === 'collect' || pc.kind === 'motion_layout') {
        return {
          visible: true,
          scope: 'collect',
          targetId: String(pc.id),
          subTab: pc.kind,
          selBlock: null,
          selKey: `pinned:${pc.kind}:${pc.id}`,
        };
      }
    }

    if (st.tab === 'projects' && st.pid) {
      const form = document.querySelector('#projectDetail #trForm[data-selection], #projectDetail .clip-editor[data-selection]');
      const selected = form?.dataset;
      const sb = selected ? {kind:selected.lane,clip_id:selected.selection,id:selected.start,to:selected.end}
        : st.selBlock || null;
      const sbs = !selected && Array.isArray(st.selBlocks) ? st.selBlocks : [];
      const sk = sbs.length > 1
        ? 'multi:' + sbs.map((x) => `${x.kind || ''}:${x.id || x.key || ''}:${x.i ?? ''}:${x.name || x.word || ''}`).join('|')
        : (sb ? `${sb.kind || ''}:${sb.clip_id || sb.id || sb.key || ''}:${sb.i ?? ''}` : '');
      return {
        visible: true,
        scope: 'project',
        targetId: String(st.pid),
        subTab: '',
        selBlock: sb,
        selBlocks: sbs,
        selKey: sk,
      };
    }

    if (st.tab === 'projects') {
      return {
        visible: true,
        scope: 'home',
        targetId: '',
        subTab: 'projects',
        selBlock: null,
        selKey: 'projects_list',
      };
    }

    if (st.tab === 'drafts') {
      return {
        visible: true,
        scope: 'draft',
        targetId: '',
        subTab: 'list',
        selBlock: null,
        selKey: 'draft_list',
      };
    }

    if (st.tab === 'review') {
      const rSub = (typeof RV2 !== 'undefined' && RV2 && RV2.view) ? RV2.view : 'create';
      return {
        visible: true,
        scope: 'review',
        targetId: '',
        subTab: rSub,
        selBlock: null,
        selKey: `review:${rSub}`,
      };
    }

    if (st.tab === 'breakdowns' || st.tab === 'collect' || st.tab === 'library') {
      const sub = st.tab === 'library' ? `library:${st.sub || 'layouts'}` : st.tab;
      const modalOpen = !!document.querySelector('#modal:not([hidden])');
      const openTid = modalOpen
        ? (st.tab === 'breakdowns' ? (window.__odOpenBid || '') : st.tab === 'collect' ? (window.__odOpenNoteId || '') : (st.tab === 'library' && (st.sub || 'layouts') === 'layouts' ? (window.__odOpenLayout || '') : ''))
        : '';
      return {
        visible: true,
        scope: 'collect',
        targetId: String(openTid || ''),
        subTab: sub,
        selBlock: null,
        selKey: `collect:${sub}:${openTid || ''}`,
      };
    }

    if (st.tab === 'home') {
      // 首页已与中央主输入框合一，不再重复显示底部悬浮窗
      return {
        visible: false,
        scope: 'home',
        targetId: '',
        subTab: '',
        selBlock: null,
        selKey: 'home',
      };
    }

    return { visible: false, scope: '', targetId: '', subTab: '', selBlock: null, selKey: '' };
  }

  function refreshHostView() {
    if (S.scope === 'project') {
      try { LAST = ''; } catch (e) {}
      if (typeof renderProject === 'function') renderProject();
    } else if (S.scope === 'draft') {
      if (S.targetId && document.getElementById('wrFull') && typeof wrLoad === 'function') {
        wrLoad();
      } else if (typeof renderDrafts === 'function') {
        renderDrafts();
      }
    } else if (S.scope === 'review') {
      if (typeof renderReview === 'function') renderReview();
    } else if (S.scope === 'collect') {
      const st = getAppState();
      (async () => {
        try {
          if (typeof refreshLib === 'function') await refreshLib(true);
        } catch (e) {}
        if (!st) return;
        if (st.tab === 'breakdowns' && typeof renderBreakdowns === 'function') renderBreakdowns();
        else if (st.tab === 'collect' && typeof renderCollect === 'function') renderCollect();
        else if (st.tab === 'library' && typeof renderLib === 'function') {
          renderLib();
          if (window.__odOpenLayout && document.querySelector('#modal:not([hidden])') && typeof openLayout === 'function') {
            openLayout(window.__odOpenLayout);
          }
        }
      })();
    } else if (S.scope === 'home') {
      if (typeof homeRefresh === 'function') homeRefresh();
    }
  }

  function activeQuickList() {
    if (S.scope === 'footage') return QUICK_FOOTAGE;
    if (S.scope === 'project') return QUICK_PROJECT;
    if (S.scope === 'draft') return S.targetId ? QUICK_DRAFT_OPEN : QUICK_DRAFT_LIST;
    if (S.scope === 'review') return QUICK_REVIEW;
    if (S.scope === 'collect') {
      if ((S.pinnedCard && S.pinnedCard.kind === 'motion_layout') || (S.subTab === 'library:layouts' && S.targetId)) {
        return QUICK_MOTION_LAYOUT;
      }
      return QUICK_COLLECT;
    }
    return QUICK_HOME;
  }

  function scopeMeta() {
    if (S.scope === 'footage') return {
      title:'OneDraft 素材剪辑 Agent',fab:'呼出素材剪辑 Agent',
      placeholder:'询问剪辑步骤，或让助手调整选中片段的速度、音量和文字…',
      empty:'发消息时，助手会收到已勾选素材的描述、剪辑要求和片段信息，不发送视频。<br>可先选一段，再输入「把这段调到 1.2 倍速」。采纳前不会改动时间线。',
      applyBtn:'查看调整方案',diffTitle:'建议修改'
    };
    if (S.scope === 'project') {
      return {
        title: '✦ OneDraft 导演 Agent',
        fab: '✦ 呼出导演 Agent',
        placeholder: '例如，字幕改为 12 号，小窗轻盈上浮，当前动效透明叠加到口播…',
        empty: '可以调整字幕、标题、口播小窗和动效合成方式。先选片段，再描述想要的效果，确认后应用。',
        applyBtn: '✓ 应用到时间线',
        diffTitle: '拟执行项目变更',
      };
    }
    if (S.scope === 'draft' && S.targetId) {
      return {
        title: '✦ OneDraft 写稿 Agent',
        fab: '✦ 呼出写稿 Agent',
        placeholder: '直接指挥修改当前草稿（如：开头更狠一点、压短选中句子、换 3 个标题、生成导演稿）…',
        empty: '已自动读取当前草稿的口播稿、标题与导演稿。<br>在稿纸上划选句子后提问，会精准只改你选中的那几句，且支持一键撤销。',
        applyBtn: '✓ 应用到当前草稿',
        diffTitle: '拟执行草稿变更',
      };
    }
    if (S.scope === 'draft') {
      return {
        title: '✦ OneDraft 草稿箱 Agent',
        fab: '✦ 呼出草稿 Agent',
        placeholder: '问问草稿箱进度，或直接新建草稿/项目（如：新建一条竖版选题草稿…）…',
        empty: '已读取当前草稿箱列表。你可以让我盘点草稿进度、新建选题草稿，或点开某条草稿进入精修。',
        applyBtn: '✓ 确认执行',
        diffTitle: '拟执行操作',
      };
    }
    if (S.scope === 'review') {
      return {
        title: '✦ OneDraft 复盘 Agent',
        fab: '✦ 呼出复盘 Agent',
        placeholder: '问问近期数据归因，或直接对话补录各平台播放/点赞/涨粉数据…',
        empty: '已读取当前复盘看板的所有视频数据与元素对比。<br>你可以直接切换模型做数据诊断，或一句话补录小红书/抖音/B站数据快照（确认后写入，支持撤销）。',
        applyBtn: '✓ 写入复盘数据',
        diffTitle: '拟执行复盘操作',
      };
    }
    if (S.scope === 'collect') {
      return {
        title: '✦ OneDraft 对标与素材库 Agent',
        fab: '✦ 呼出对标 Agent',
        placeholder: '贴入对标视频/文稿让 AI 拆解生成报告，或直接新增/修改开头结构、结构库、动效库…',
        empty: '已读取当前对标库、采集箱与六大素材库（开头/结构/标题/封面/包装/动效）。<br>可直接切换模型对话拆解对标，一键保存拆解报告并写入结构库或动效库，支持撤销。',
        applyBtn: '✓ 写入对标 / 素材库',
        diffTitle: '拟执行对标与素材库变更',
      };
    }
    return {
      title: '✦ OneDraft 首页 Agent',
      fab: '✦ 呼出首页 Agent',
      placeholder: '问问首页视频进度，或直接新建草稿、新建项目、启动 AI 写稿流水线…',
      empty: '已读取首页视频进度看板与正在进行的 AI 任务。你可以随时询问进度、新建草稿或新建项目。',
      applyBtn: '✓ 确认执行',
      diffTitle: '拟执行操作',
    };
  }

  function ctxLabel(sb, scope, targetId, subTab) {
    const sc = scope || S.scope;
    const tid = targetId !== undefined ? targetId : S.targetId;
    const st = subTab !== undefined ? subTab : S.subTab;

    if (S.pinnedCard && S.pinnedCard.id && String(tid) === String(S.pinnedCard.id)) {
      const kCn = S.pinnedCard.kind === 'draft' ? '草稿' : S.pinnedCard.kind === 'breakdown' ? '对标' : S.pinnedCard.kind === 'motion_layout' ? '版式' : '笔记';
      return `📌 ${kCn} · ${S.pinnedCard.title || S.pinnedCard.id}`;
    }

    if (sc === 'footage') return sb?.ids?.length ? `已选 ${sb.ids.length} 个片段` : '素材剪辑 · 全片';
    if (sc === 'draft') {
      if (!tid) return '草稿箱';
      const ids = sb && Array.isArray(sb.ids) ? sb.ids : [];
      if (ids.length) {
        const preview = ids.length <= 3 ? ids.join('、') : `${ids.slice(0, 2).join('、')} 等${ids.length}句`;
        return `草稿 · ${preview}`;
      }
      const tabCn = { voice: '口播稿', director: '导演稿', publish: '发布文案' }[st] || '整篇';
      return `当前草稿 · ${tabCn}`;
    }

    if (sc === 'review') return '复盘看板';
    if (sc === 'collect') {
      if (tid) return `${st === 'collect' ? '当前笔记' : st === 'library:layouts' ? '当前版式' : '当前对标'} · ${tid}`;
      if (st === 'collect') return '采集箱';
      if (st && st.startsWith('library')) return '素材库';
      return '对标库';
    }
    if (sc === 'home') return '首页看板';

    if (!sb) return '当前项目 · 全片';
    const id = sb.clip_id || sb.id || sb.key || '';
    const kmap = {
      motion_shots:'动效分镜',materials:'素材',screen_shots:'录屏',aroll_shots:'口播画面',cap2:'译文字幕',
      line: '分镜', fx: 'B-Roll', camfx: '运镜', pfx: '特效', sfx: '音效', kw: '关键词', cap: '字幕', screen: '录屏'
    };
    const kn = kmap[sb.kind] || '';
    if (id) return `@${id}${kn ? ' · ' + kn : ''}`;
    if (kn) return `@${kn}`;
    return '当前项目 · 全片';
  }

  function ctxShortId(sb) {
    if (!sb) return '';
    if (Array.isArray(sb.ids) && sb.ids.length) return sb.ids.join('、');
    return sb.id || sb.key || '';
  }

  // ---------------- DOM 挂载 ----------------
  const layer = document.createElement('div');
  layer.className = 'od-ag-layer od-ag-hidden';
  layer.id = 'odAgentLayer';
  layer.innerHTML = `
    <div class="od-ag-shell" id="odAgShell">
      <div class="od-ag-pop collapsed" id="odAgPop">
        <div class="od-ag-head">
          <div class="od-ag-title">
            <span id="odAgTitleText">✦ OneDraft 导演 Agent</span>
          </div>
          <div class="od-ag-tools">
            <select class="od-ag-model" id="odAgModel" title="切换本地 Agent 订阅 / Coding 套餐 / API 模型"></select>
            <button class="od-ag-ibtn" id="odMake">制作视频</button>
            <button class="od-ag-ibtn" id="odAgCfg" title="去常用设置添加或管理 Agent 订阅与 Coding 套餐">⚙ 套餐</button>
            <button class="od-ag-ibtn" id="odAgClear" title="清空当前页面对话">清空</button>
          </div>
        </div>
        <div class="od-ag-body" id="odAgBody"></div>
        <div class="od-ag-chips" id="odAgChips"></div>
        <div class="od-ag-pop-ctxbar" id="odAgPopCtxBar">
          <span class="od-ag-ctx" id="odAgPopCtx">全片</span>
        </div>
      </div>
      <div class="od-ag-cap">
        <button type="button" class="od-ag-spark" id="odAgSpark" title="点此缩成右下角角标">✦</button>
        <span class="od-ag-ctx" id="odAgCapCtx">全片</span>
        <input class="od-ag-input" id="odAgInput" placeholder="告诉 OneDraft 想怎么改…">
        <button class="od-ag-cbtn" id="odAgToggle"><svg class="od-ag-chev" viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M2.5 7.5L6 4l3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg><span>展开对话</span></button>
        <button class="od-ag-send" id="odAgSend">发送</button>
      </div>
    </div>
  `;

  const fab = document.createElement('button');
  fab.className = 'od-ag-fab';
  fab.id = 'odAgFab';
  fab.innerHTML = '✦ 呼出 Agent';

  function mount() {
    if (!document.body.contains(layer)) document.body.appendChild(layer);
    if (!document.body.contains(fab)) document.body.appendChild(fab);
  }

  // ---------------- 渲染 ----------------
  function setDockMode(mode) {
    S.dockMode = mode;
    try { localStorage.setItem('od-agent-dock', mode); } catch (e) {}
    renderDock();
  }

  function renderDock() {
    const shell = document.getElementById('odAgShell');
    const pop = document.getElementById('odAgPop');
    const tog = document.getElementById('odAgToggle');
    if (!shell || !pop) return;

    if (!S.visible) {
      document.body.classList.remove('od-ag-active');
      layer.classList.add('od-ag-hidden');
      fab.classList.remove('show');
      return;
    }

    document.body.classList.add('od-ag-active');
    if (S.dockMode === 'corner') {
      layer.classList.add('od-ag-hidden');
      pop.classList.add('collapsed');
      shell.classList.remove('expanded');
      fab.classList.add('show');
    } else {
      layer.classList.remove('od-ag-hidden');
      fab.classList.remove('show');
      const isExp = S.dockMode === 'expanded';
      pop.classList.toggle('collapsed', !isExp);
      shell.classList.toggle('expanded', isExp);
      if (tog) tog.innerHTML = `<svg class="od-ag-chev${isExp ? ' down' : ''}" viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M2.5 7.5L6 4l3.5 3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg><span>${isExp ? '收起对话' : '展开对话'}</span>`;
    }
  }

  function renderCtx() {
    const meta = scopeMeta();
    const txt = (S.scope === 'project' && Array.isArray(S.selBlocks) && S.selBlocks.length > 1) ? `已多选 ${S.selBlocks.length} 个模块（${S.selBlocks.slice(0, 4).map((x) => x.id || x.key || x.kind).join('、')}${S.selBlocks.length > 4 ? '…' : ''}）` : ctxLabel(S.selBlock);
    const isPinned = !!(S.pinnedCard && S.pinnedCard.id && String(S.targetId) === String(S.pinnedCard.id));
    const pillHtml = isPinned
      ? `<span class="od-ag-ctx-txt" title="${escHtml(txt)}">${escHtml(txt)}</span><button type="button" class="od-ag-unpin" data-ag-unpin-card="1" title="取消锁定，恢复跟随当前页面">×</button>`
      : `<span class="od-ag-ctx-txt" title="${escHtml(txt)}">${escHtml(txt)}</span>`;
    const c1 = document.getElementById('odAgPopCtx');
    const c2 = document.getElementById('odAgCapCtx');
    const tEl = document.getElementById('odAgTitleText');
    const inp = document.getElementById('odAgInput');
    if (c1) { c1.innerHTML = pillHtml; c1.classList.toggle('pinned', isPinned); }
    if (c2) { c2.innerHTML = pillHtml; c2.classList.toggle('pinned', isPinned); }
    if (tEl) tEl.textContent = meta.title;
    if (inp) inp.placeholder = isPinned ? `已锁定「${S.pinnedCard.title || S.pinnedCard.id}」，直接说想怎么分析或修改…` : meta.placeholder;
    fab.innerHTML = meta.fab;
  }

  function renderModels() {
    const sel = document.getElementById('odAgModel');
    if (!sel) return;
    if (!S.providers.length) {
      sel.innerHTML = '<option value="">默认模型</option>';
      return;
    }
    const groups = [
      ['cli', '🖥️ 本地 Agent 订阅', (p) => p.kind === 'cli'],
      ['coding_plan', '🎟️ Coding / Token 套餐', (p) => p.kind !== 'cli' && p.group === 'coding_plan'],
      ['api', '🔌 API 模型', (p) => p.kind !== 'cli' && p.group !== 'coding_plan'],
    ];
    const mkOpt = (p) => {
      const flag = p.kind === 'cli'
        ? (p.cli_found ? '' : '（未检测到命令）')
        : (p.has_key ? '' : '（未配 Key）');
      const label = `仅本次 · ${p.name || p.id}${p.model ? ' · ' + p.model : ''}${flag}`;
      return `<option value="${escHtml(p.id)}" ${p.id === S.provider ? 'selected' : ''}>${escHtml(label)}</option>`;
    };
    sel.innerHTML = `<option value="">跟随助手 · ${escHtml(S.defaultModel)}</option>` + groups.map(([, title, fn]) => {
      const arr = S.providers.filter(fn);
      return arr.length ? `<optgroup label="${escHtml(title)}">${arr.map(mkOpt).join('')}</optgroup>` : '';
    }).join('');
  }

  function renderMessages() {
    const body = document.getElementById('odAgBody');
    const chips = document.getElementById('odAgChips');
    const sendBtn = document.getElementById('odAgSend');
    if (!body) return;

    const meta = scopeMeta();
    const quickList = activeQuickList();

    const studio = body.querySelector('#odStudio');
    if (!S.messages.length && !S.busy) {
      body.innerHTML = `<div class="od-ag-empty">${meta.empty}</div>`;
    } else {
      let html = S.messages.map((m) => {
        if (m.role === 'user') {
          const sb = m.sel_block;
          const hasTag = sb && (sb.id || sb.key || (Array.isArray(sb.ids) && sb.ids.length));
          const tag = hasTag
            ? `<span style="opacity:.82;font-size:11px;margin-right:6px;">[${escHtml(ctxLabel(sb))}]</span>` : '';
          return `<div class="od-ag-msg user">${tag}${escHtml(m.text)}</div>`;
        }
        const ops = Array.isArray(m.ops) ? m.ops : [];
        let diffHtml = '';
        if (ops.length) {
          const isApplying = S.applyingId === m.id;
          const rows = ops.map((o) => {
            const mTag = OP_TAG[o.op] || [o.op || '变更', ''];
            return `<div class="od-ag-diff-row"><span class="od-ag-tag ${mTag[1]}">${escHtml(mTag[0])}</span><span>${escHtml(o.summary || o.op)}</span></div>`;
          }).join('');
          const status = m.applied ? '✓ 已生效' : m.undone ? '↩ 已撤销' : '待确认';
          const linkBtns = (Array.isArray(m.links) ? m.links : []).map((lk) =>
            `<button class="od-ag-btn" data-ag-open-kind="${escHtml(lk.kind || '')}" data-ag-open-id="${escHtml(lk.id || '')}">↗ ${escHtml(lk.label || '打开')}</button>`
          ).join('');
          const undoBtn = m.undo_id
            ? `<button class="od-ag-btn" data-ag-undo="${escHtml(m.id)}" ${isApplying ? 'disabled' : ''}>↩ 撤销</button>`
            : '';
          const foot = m.applied
            ? `${linkBtns}${undoBtn}<span class="od-ag-btn done">✓ 已应用</span>`
            : `<button class="od-ag-btn apply" data-ag-apply="${escHtml(m.id)}" ${isApplying ? 'disabled' : ''}>${isApplying ? '执行中…' : meta.applyBtn}</button>`;
          const resNote = (m.results && m.results.length) || (m.errors && m.errors.length)
            ? `<div class="od-ag-res-note">${escHtml((m.results || []).join('；'))}${m.errors && m.errors.length ? ' <span style="color:var(--err)">⚠ ' + escHtml(m.errors.join('；')) + '</span>' : ''}</div>`
            : '';
          diffHtml = `
            <div class="od-ag-diff">
              <div class="od-ag-diff-h"><span>${meta.diffTitle} (${ops.length} 项)</span><span>${status}</span></div>
              <div class="od-ag-diff-list">${rows}</div>
              ${resNote}
              <div class="od-ag-diff-f">${foot}</div>
            </div>`;
        }
        return `<div class="od-ag-msg agent"><div>${escHtml(m.text).replace(/\n/g, '<br>')}</div>${diffHtml}</div>`;
      }).join('');
      if (S.busy) {
        html += `<div class="od-ag-msg thinking">✦ 正在思考…</div>`;
      }
      body.innerHTML = html;
    }
    if (studio?.dataset.scopeKey === S.scopeKey) body.append(studio);
    body.scrollTop = body.scrollHeight;

    if (chips) {
      const cqScope = S.scope || 'home';
      const customs = (window.OD_CUSTOM_QUICK && window.OD_CUSTOM_QUICK.list) ? window.OD_CUSTOM_QUICK.list(cqScope) : [];
      chips.innerHTML =
        `<button type="button" class="od-ag-qchip od-ag-qadd" id="odAgAddQuick" title="添加当前页面的自定义快捷指令">+ 快捷指令</button>` +
        quickList.map((q, i) => `<button type="button" class="od-ag-qchip" data-ag-q="${i}">${escHtml(q.label)}</button>`).join('') +
        customs.map((c) => `<span class="od-ag-qchip custom" data-ag-cq="${escHtml(c.id)}" title="${escHtml(c.prompt)}"><span class="od-ag-qtxt">${escHtml(c.label)}</span><button type="button" class="od-ag-qdel" data-ag-cq-del="${escHtml(c.id)}" title="删除这条快捷指令">×</button></span>`).join('');
    }
    if (sendBtn) {
      sendBtn.disabled = S.busy;
      sendBtn.textContent = S.busy ? '思考中…' : '发送';
    }
  }

  // ---------------- 网络请求 ----------------
  async function loadProviders() {
    try {
      const r = await api('/api/ai/config');
      const map = (r && r.providers) || {};
      S.providers = Object.keys(map).map((k) => ({ id: k, ...map[k] }));
      S.defaultModel = map[r.tasks?.project_agent]?.name || r.tasks?.project_agent || '未配置';
      S.provider = '';
      renderModels();
    } catch (e) {}
  }

  async function loadHistory(scope, targetId) {
    const reqKey = `${scope}:${targetId}`;
    try {
      const q = `scope=${encodeURIComponent(scope)}&id=${encodeURIComponent(targetId || '')}`;
      const r = scope === 'footage' ? await Footage.agent(targetId,'history') : await api(`/api/agent/history?${q}`);
      if (S.scopeKey === reqKey) {
        S.messages = (r && r.messages) || [];
        renderMessages();
      }
    } catch (e) {
      if (S.scopeKey === reqKey) {
        S.messages = [];
        renderMessages();
      }
    }
  }

  async function sendMessage(rawText) {
    syncFromHost();
    const text = (rawText || '').trim();
    if (!text || !S.visible || !S.scope || S.busy) return;
    // 如果当前在草稿编辑器且有未保存改动，先落盘再让后端读取最新内容
    if (S.scope === 'draft' && S.targetId && typeof wrSave === 'function') {
      try { await wrSave(); } catch (e) {}
    }
    setDockMode('expanded');
    if (Studio.wants(text)) { await Studio.prepare(text,S.scope,S.targetId); return; }
    S.busy = true;
    const reqKey = S.scopeKey;
    const tempId = 'tmp_' + Date.now();
    S.messages.push({ id: tempId, role: 'user', text, sel_block: S.selBlock });
    renderMessages();
    try {
      const r = S.scope === 'footage'
        ? await Footage.agent(S.targetId,'chat',{message:text,provider:S.provider||''})
        : await api('/api/agent/chat', {
        scope: S.scope,
        id: S.targetId || '',
        message: text,
        provider: S.provider || '',
        sel_block: S.selBlock || null,
        sel_blocks: (S.scope === 'project' && Array.isArray(S.selBlocks)) ? S.selBlocks : [],
        page_meta: { sub_tab: S.subTab || '', pinned_kind: (S.pinnedCard && S.pinnedCard.kind) || (S.subTab === 'library:layouts' && S.targetId ? 'motion_layout' : '') },
      });
      if (S.scopeKey === reqKey) {
        S.messages = S.messages.filter((m) => m.id !== tempId);
        if (r.user_msg) S.messages.push(r.user_msg);
        if (r.agent_msg) S.messages.push(r.agent_msg);
      }
    } catch (ex) {
      if (S.scopeKey === reqKey) {
        S.messages = S.messages.filter((m) => m.id !== tempId);
      }
      notify(ex.message || 'Agent 调用失败', true);
    } finally {
      S.busy = false;
      S.provider = ''; renderModels();
      renderMessages();
    }
  }

  async function applyMessage(msgId) {
    if (!S.scope || S.applyingId) return;
    if (S.scope === 'draft' && S.targetId && typeof wrSave === 'function') {
      try { await wrSave(); } catch (e) {}
    }
    S.applyingId = msgId;
    renderMessages();
    try {
      if (S.scope === 'footage') {
        const key=S.scopeKey;
        await Footage.agent(S.targetId,'review',{msg_id:msgId});
        if (key === S.scopeKey) setDockMode('capsule');
        return;
      }
      const r = await api('/api/agent/apply', {
        scope: S.scope,
        id: S.targetId || '',
        msg_id: msgId,
      });
      if (r.messages) S.messages = r.messages;
      if (r && r.has_bg_job && typeof jobDock === 'function') jobDock();
      refreshHostView();
    } catch (ex) {
      notify(ex.message || '应用失败', true);
    } finally {
      S.applyingId = '';
      renderMessages();
    }
  }

  async function undoMessage(msgId) {
    if (!S.scope || S.applyingId) return;
    S.applyingId = msgId;
    renderMessages();
    try {
      const r = await api('/api/agent/undo', {
        scope: S.scope,
        id: S.targetId || '',
        msg_id: msgId,
      });
      if (r.messages) S.messages = r.messages;
      refreshHostView();
    } catch (ex) {
      notify(ex.message || '撤销失败', true);
    } finally {
      S.applyingId = '';
      renderMessages();
    }
  }

  async function clearChat() {
    if (!S.scope) return;
    try {
      const key=S.scopeKey;
      if (S.scope === 'footage') await Footage.agent(S.targetId,'clear');
      else await api('/api/agent/clear', { scope: S.scope, id: S.targetId || '' });
      if (key !== S.scopeKey) return;
      document.querySelector('#odAgBody #odStudio [data-op=close]')?.click();
      S.messages = [];
      renderMessages();
    } catch (ex) {
      notify(ex.message || '清空失败', true);
    }
  }

  function focusInput() {
    syncFromHost();
    if (!S.visible) return;
    if (S.dockMode === 'corner') setDockMode('capsule');
    setTimeout(() => {
      const inp = document.getElementById('odAgInput');
      if (inp) inp.focus();
    }, 30);
  }

  // ---------------- 状态同步循环（轻量非侵入） ----------------
  function syncFromHost() {
    const d = detectScope();
    if (d.visible !== S.visible) {
      S.visible = d.visible;
      renderDock();
      if (d.visible) loadProviders();
    }
    if (!d.visible) return;

    const nextKey = `${d.scope}:${d.targetId}`;
    const scopeChanged = nextKey !== S.scopeKey;
    const subChanged = d.subTab !== S.subTab;
    const selChanged = d.selKey !== S.selKey;

    if (scopeChanged) {
      if (S.scope === 'footage' || d.scope === 'footage') {
        document.getElementById('odAgInput').value = '';
      }
      S.scope = d.scope;
      S.targetId = d.targetId;
      S.subTab = d.subTab;
      S.selBlock = d.selBlock;
      S.selBlocks = Array.isArray(d.selBlocks) ? d.selBlocks : [];
      S.selKey = d.selKey;
      S.scopeKey = nextKey;
      S.messages = [];
      renderCtx();
      renderMessages();
      loadHistory(S.scope, S.targetId);
      return;
    }

    if (subChanged || selChanged) {
      S.subTab = d.subTab;
      S.selBlock = d.selBlock;
      S.selBlocks = Array.isArray(d.selBlocks) ? d.selBlocks : [];
      S.selKey = d.selKey;
      renderCtx();
    }
  }

  // ---------------- 事件绑定 ----------------
  function bindEvents() {
    layer.addEventListener('click', (e) => {
      const t = e.target;
      if (t.closest('#odAgToggle')) {
        setDockMode(S.dockMode === 'expanded' ? 'capsule' : 'expanded');
        return;
      }
      if (t.closest('#odAgSpark')) { setDockMode('corner'); return; }
      if (t.closest('[data-ag-unpin-card]')) {
        S.pinnedCard = null;
        syncFromHost();
        return;
      }
      if (t.closest('#odMake')) {
        Studio.prepare(document.getElementById('odAgInput').value,S.scope,S.targetId);
        return;
      }
      if (t.closest('#odAgCfg')) {
        if (document.getElementById('wrFull') && typeof wrClose === 'function') wrClose();
        if (typeof showTab === 'function') showTab('presets');
        setTimeout(() => { const el = document.getElementById('ps-ai'); if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' }); }, 180);
        return;
      }
      if (t.closest('#odAgClear')) { clearChat(); return; }
      if (t.closest('#odAgSend')) {
        const inp = document.getElementById('odAgInput');
        if (inp) { const v = inp.value; inp.value = ''; sendMessage(v); }
        return;
      }
      if (t.closest('#odAgAddQuick')) {
        if (window.OD_CUSTOM_QUICK) {
          const scopeCn = { footage: '素材剪辑', project: '项目页', draft: '草稿页', review: '复盘页', collect: '对标/素材库', home: '首页' }[S.scope] || '当前页';
          window.OD_CUSTOM_QUICK.openAddModal(S.scope || 'home', scopeCn, () => renderMessages());
        }
        return;
      }
      const cqDel = t.closest('[data-ag-cq-del]');
      if (cqDel) {
        e.stopPropagation();
        if (window.OD_CUSTOM_QUICK) {
          window.OD_CUSTOM_QUICK.remove(S.scope || 'home', cqDel.dataset.agCqDel);
          renderMessages();
        }
        return;
      }
      const cq = t.closest('[data-ag-cq]');
      if (cq) {
        const list = window.OD_CUSTOM_QUICK ? window.OD_CUSTOM_QUICK.list(S.scope || 'home') : [];
        const item = list.find((x) => x.id === cq.dataset.agCq);
        if (item) {
          if (item.mode === 'send') {
            sendMessage(item.prompt);
          } else {
            const inp = document.getElementById('odAgInput');
            if (inp) {
              inp.value = item.prompt;
              inp.focus();
              inp.setSelectionRange(inp.value.length, inp.value.length);
            }
          }
        }
        return;
      }
      const q = t.closest('[data-ag-q]');
      if (q) {
        const list = activeQuickList();
        const item = list[Number(q.dataset.agQ)];
        if (item) {
          if (item.fill) {
            const inp = document.getElementById('odAgInput');
            if (inp) {
              inp.value = item.fill;
              inp.focus();
              inp.setSelectionRange(inp.value.length, inp.value.length);
            }
          } else if (item.tpl) {
            sendMessage(item.tpl(ctxShortId(S.selBlock)));
          }
        }
        return;
      }
      const opBtn = t.closest('[data-ag-open-id]');
      if (opBtn) {
        const kind = opBtn.dataset.agOpenKind;
        const oid = opBtn.dataset.agOpenId;
        if (kind === 'project' && oid) {
          (async () => {
            if (document.getElementById('wrFull') && typeof wrClose === 'function') await wrClose();
            if (typeof showTab === 'function') showTab('projects');
            try { if (typeof loadProjects === 'function') await loadProjects(); } catch (err) {}
            if (typeof openProject === 'function') openProject(oid);
          })();
        } else if (kind === 'draft' && oid) {
          if (typeof showTab === 'function') showTab('drafts');
          if (typeof openWriter === 'function') openWriter(oid);
        }
        return;
      }
      const ap = t.closest('[data-ag-apply]');
      if (ap) { applyMessage(ap.dataset.agApply); return; }
      const un = t.closest('[data-ag-undo]');
      if (un) { undoMessage(un.dataset.agUndo); return; }
    });

    layer.addEventListener('change', (e) => {
      if (e.target && e.target.id === 'odAgModel') {
        S.provider = e.target.value;
      }
    });

    layer.addEventListener('keydown', (e) => {
      if (e.target && e.target.id === 'odAgInput' && e.key === 'Enter' && !e.isComposing) {
        e.preventDefault();
        const v = e.target.value;
        e.target.value = '';
        sendMessage(v);
      }
    });

    fab.addEventListener('click', () => setDockMode('capsule'));

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && S.visible && S.dockMode === 'expanded') {
        setDockMode('capsule');
      }
    });

    // 鼠标点击浮窗以外区域自动折叠为胶囊态（已固定 / 思考中 / 应用中 / 拖拽卡片时不折叠）
    document.addEventListener('pointerdown', (e) => {
      if (!S.visible || S.dockMode !== 'expanded') return;
      if (S.busy || S.applyingId || S.draggingCard) return;
      const el = (e.target && e.target.nodeType === 3) ? e.target.parentElement : e.target;
      if (el && el.closest && (el.closest('#odQuickModal,#odStudio,#odDialog,#odProduction') || el.closest('[data-od-drag-kind]'))) return;
      if (layer.contains(e.target) || fab.contains(e.target)) return;
      setDockMode('capsule');
    }, true);

    // 拖拽草稿 / 对标 / 动效版式卡片到浮窗或角标，锁定为当前上下文与修改目标
    // 使用 Pointer Events 驱动（兼容 macOS WKWebView / pywebview 与主流浏览器，避免原生 HTML5 DnD 被 WebView 吞掉）
    let pDrag = null;
    let dragGhost = null;
    let suppressClickUntil = 0;

    const removeGhost = () => {
      if (dragGhost) { dragGhost.remove(); dragGhost = null; }
      document.body.classList.remove('od-card-dragging');
    };

    const clearDragVisual = () => {
      S.draggingCard = null;
      pDrag = null;
      removeGhost();
      layer.classList.remove('od-ag-drop-active', 'od-ag-drop-over');
      fab.classList.remove('od-ag-drop-active', 'od-ag-drop-over');
      document.querySelectorAll('.od-dragging-card').forEach((el) => el.classList.remove('od-dragging-card'));
    };

    const hitTarget = (x, y) => {
      const pad = 18;
      if (S.visible && S.dockMode !== 'corner') {
        const sh = document.getElementById('odAgShell');
        if (sh) {
          const r = sh.getBoundingClientRect();
          if (r.width > 0 && r.height > 0 && x >= r.left - pad && x <= r.right + pad && y >= r.top - pad && y <= r.bottom + pad) {
            return 'layer';
          }
        }
      }
      if (fab.classList.contains('show')) {
        const r = fab.getBoundingClientRect();
        if (r.width > 0 && r.height > 0 && x >= r.left - pad && x <= r.right + pad && y >= r.top - pad && y <= r.bottom + pad) {
          return 'fab';
        }
      }
      return '';
    };

    const pinDroppedCard = (payload) => {
      if (!payload || !payload.kind || !payload.id) return;
      S.pinnedCard = payload;
      setDockMode('expanded');
      syncFromHost();
      setTimeout(() => {
        const inp = document.getElementById('odAgInput');
        if (inp) inp.focus();
      }, 60);
    };

    // 阻止 WKWebView / 浏览器对 [data-od-drag-kind] 卡片启动原生图片/链接拖拽，统一交由 Pointer 拖拽处理
    document.addEventListener('dragstart', (e) => {
      const el = (e.target && e.target.nodeType === 3) ? e.target.parentElement : e.target;
      if (!el || !el.closest) return;
      if (el.closest('.tl-chip, #drop .file, .wd-item, input, textarea, select')) return;
      if (el.closest('[data-od-drag-kind]')) {
        e.preventDefault();
      }
    }, true);

    document.addEventListener('pointerdown', (e) => {
      if (e.button !== 0) return;
      const el = (e.target && e.target.nodeType === 3) ? e.target.parentElement : e.target;
      if (!el || !el.closest) return;
      if (el.closest('.tl-chip, #drop .file, .wd-item, button, a, input, textarea, select, summary, label')) return;
      const cardEl = el.closest('[data-od-drag-kind]');
      if (!cardEl) return;
      const kind = cardEl.dataset.odDragKind;
      const id = cardEl.dataset.odDragId;
      if (!kind || !id) return;
      const title = (cardEl.dataset.odDragTitle || id).trim();
      pDrag = {
        cardEl,
        payload: { kind, id, title },
        startX: e.clientX,
        startY: e.clientY,
        active: false,
      };
    }, true);

    document.addEventListener('pointermove', (e) => {
      if (!pDrag) return;
      if ((e.buttons & 1) === 0) {
        if (pDrag.active) clearDragVisual();
        else pDrag = null;
        return;
      }
      if (!pDrag.active) {
        if (Math.hypot(e.clientX - pDrag.startX, e.clientY - pDrag.startY) < 8) return;
        pDrag.active = true;
        S.draggingCard = pDrag.payload;
        pDrag.cardEl.classList.add('od-dragging-card');
        document.body.classList.add('od-card-dragging');
        if (S.visible) {
          layer.classList.add('od-ag-drop-active');
          fab.classList.add('od-ag-drop-active');
        }
        dragGhost = document.createElement('div');
        dragGhost.className = 'od-ag-drag-ghost';
        dragGhost.textContent = `✦ 拖入 Agent：${pDrag.payload.title}`;
        document.body.appendChild(dragGhost);
      }
      if (dragGhost) {
        dragGhost.style.transform = `translate3d(${Math.round(e.clientX + 14)}px, ${Math.round(e.clientY + 14)}px, 0)`;
      }
      const hit = hitTarget(e.clientX, e.clientY);
      layer.classList.toggle('od-ag-drop-over', hit === 'layer');
      fab.classList.toggle('od-ag-drop-over', hit === 'fab');
    }, true);

    const finishPointerDrag = (e, cancelled) => {
      if (!pDrag) return;
      const wasActive = pDrag.active;
      const payload = pDrag.payload;
      const hit = (!cancelled && wasActive && e) ? hitTarget(e.clientX, e.clientY) : '';
      clearDragVisual();
      if (wasActive) {
        suppressClickUntil = Date.now() + 260;
        if (hit) pinDroppedCard(payload);
      }
    };

    document.addEventListener('pointerup', (e) => finishPointerDrag(e, false), true);
    document.addEventListener('pointercancel', (e) => finishPointerDrag(e, true), true);
    window.addEventListener('blur', () => finishPointerDrag(null, true));

    document.addEventListener('click', (e) => {
      if (Date.now() < suppressClickUntil) {
        e.preventDefault();
        e.stopPropagation();
        return;
      }
      setTimeout(syncFromHost, 30);
    }, true);
  }

  window.addEventListener('DOMContentLoaded', () => {
    mount();
    Studio.resume();
    bindEvents();
    renderCtx();
    renderMessages();
    loadProviders();
    syncFromHost();
    setInterval(() => { if (!document.hidden) syncFromHost(); }, 900);
  });

  window.OD_AGENT = {
    sync: syncFromHost,
    openWithPrompt: (prefill) => {
      syncFromHost();
      setDockMode('expanded');
      setTimeout(() => {
        const inp = document.getElementById('odAgInput');
        if (inp) {
          if (prefill && !inp.value.trim()) inp.value = prefill;
          inp.focus();
        }
      }, 60);
    },
    reloadModels: loadProviders,
    focusInput,
    send: sendMessage,
    pinCard: (kind, id, title) => {
      S.pinnedCard = { kind, id: String(id), title: title || String(id) };
      setDockMode('expanded');
      syncFromHost();
    },
    unpinCard: () => {
      S.pinnedCard = null;
      syncFromHost();
    },
  };
})();
