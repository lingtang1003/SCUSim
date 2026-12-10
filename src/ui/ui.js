/**
 * SCUSim · UI 表现层（负责人 C · 寇豆码）
 *
 * 视觉形态：橙光式「视觉小说（VN）」——
 *   全屏场景背景 + 立绘 + 底部半透明对话框 + 中央选项条 + 右侧菜单抽屉。
 *
 * 设计红线（与 M1 一致，测试 tests/verify_ui.mjs 会扫描）：
 *  - 本文件【零 import】。不引入 core / events / storage / config 任何模块。
 *  - 所有状态变更【只经 callbacks】，UI 只读 state，绝不回写 GameState。
 *  - DOM 一律经 ctx.doc 注入（浏览器传 document，测试传桩）。
 *  - 不使用原生随机、不直接访问浏览器持久化能力；外观/场景属于 UI 内部视图状态。
 *
 * 素材契约：见 assets/README.md
 *  背景 → assets/bg/<scene>.jpg，缺失时自动回落到内置 CSS 渐变场景；
 *  立绘 → assets/char/<id>.png，APPEARANCES[i].art 为 true 时启用。
 *  美术到位后把 ART.enabled 置为 true（或告诉我，我来改）。
 *
 * createApp({ config, callbacks, doc?, appearance? }) -> {
 *   mount(rootEl, options?), render(state, view?), setAppearance(id),
 *   showEvent(ev), showEnding(e), showError(msg), showToast(msg),
 *   showGallery(g), showSettings(settings, onSave), showBacklog(),
 *   openMenu(), closeOverlay(), startCreation(), startTitle(hasSave)
 * }
 */

// ---------------------------------------------------------------------------
// 一、常量与展示元数据
// ---------------------------------------------------------------------------

const ATTRIBUTE_META = [
  { key: 'knowledge', name: '学识', icon: '📖' },
  { key: 'social', name: '社交', icon: '💬' },
  { key: 'health', name: '健康', icon: '🍀' },
  { key: 'money', name: '金钱', icon: '💰' },
];

const TOTAL_POINTS = 20; // 属性分配总和硬约束（与 balance.attributePointTotal 一致）
const REQUIRED_TAGS = 3; // 标签数量硬约束
const ATTR_DISPLAY_MAX = 60; // 属性条填充百分比的展示上限
const NEXT_WEEK_TEXT = '进入下一周';

/**
 * 美术开关：素材就位后置为 true。
 * 关闭时不会向服务器请求不存在的图片，场景完全由 CSS 渐变绘制。
 */
const ART = {
  enabled: true,
  bgDir: 'assets/bg/',
  charDir: 'assets/char/',
};

/**
 * 背景图库：每一张图就是一个"地点"，自带地点标签（HUD 右上）与落点旁白。
 * art 对应 assets/bg/ 下的文件名。
 */
const BG = {
  libraryHall: { art: 'library-hall.jpg', label: '江安 · 图书馆', line: '（白长廊把阳光切成一条条，风从柱子之间穿过去）' },
  belltower: { art: 'belltower.jpg', label: '江安 · 不高山', line: '（钟楼的指针在树影里慢慢走，整点会响一声）' },
  mingyuan: { art: 'mingyuan-lake.jpg', label: '江安 · 明远湖', line: '（落日把湖面染成橘色，湖边的树叶被风翻过来）' },
  riverside: { art: 'riverside-hall.jpg', label: '江安 · 文科楼', line: '（临水的楼亮着灯，倒影在水里轻轻晃）' },
  jiangjie: { art: 'jiangjie-hall.jpg', label: '望江 · 江姐纪念馆', line: '（青砖门楣上写着「江姐纪念馆」，院子里很静）' },
  library: { art: 'library.jpg', label: '江安 · 图书馆', line: '（图书馆的玻璃幕墙反着光，台阶上有人坐着背书）' },
  classScreen: { art: 'classroom-screen.jpg', label: '教学楼 · 教室', line: '（投影还亮着「欢迎你，新同学」，你从第一页开始抄）', oddSemesterFirstWeek: true },
  classSunlit: { art: 'classroom-sunlit.jpg', label: '教学楼 · 午后教室', line: '（阳光斜进来，粉笔灰在光柱里慢慢往上飘）' },
  classEmpty: { art: 'classroom-empty.jpg', label: '教学楼 · 空教室', line: '（教室里只有你和窗外的树影，安静得能听见笔尖）' },
  classPodium: { art: 'classroom-podium.jpg', label: '教学楼 · 讲台旁', line: '（讲台上摊着上节课的讲义，粉笔灰在光里飘）' },
  corridor: { art: 'corridor.jpg', label: '教学楼 · 走廊', line: '（走廊尽头的门虚掩着，夕阳把地砖照成一条光带）' },
  activityWall: { art: 'activity-wall.jpg', label: '活动室 · 展板墙', line: '（展板上钉满了活动照片，有人把「不止画画」写得很大）' },
  plaza: { art: 'plaza-flowerbed.jpg', label: '江安 · 活动中心门口', line: '（活动中心门口停满了共享单车，花坛开得正热闹）' },
  field: { art: 'field-track.jpg', label: '江安 · 二号体育场', line: '（足球场上有人在跑，红色跑道被太阳晒得发烫）' },
  gym: { art: 'gym-badminton.jpg', label: '江安 · 体育馆', line: '（球拍挥到手臂发酸，馆里的灯白得有点刺眼）' },
  canteen: { art: 'canteen.jpg', label: '江安 · 东园食堂', line: '（食堂的窗口排起长队，餐盘碰撞的声音此起彼伏）' },
  hotpot: { art: 'hotpot.jpg', label: '校外 · 火锅店', line: '（牛油锅咕嘟咕嘟地响，几只杯子在半空中碰在一起）' },
  bar: { art: 'bar-live.jpg', label: '校外 · 酒吧', line: '（驻唱刚开口，整间屋子的人一起安静了两秒）' },
  duskRoad: { art: 'dusk-road.jpg', label: '江安 · 环行大道', line: '（路灯一盏一盏亮起来，你沿着林荫道慢慢往回走）' },
  river: { art: 'river-bridge.jpg', label: '江安 · 长桥', line: '（江安河的水把晚霞揉碎，桥栏杆还是温的）' },
  lawn: { art: 'lawn-pavilion.jpg', label: '江安 · 不高山', line: '（草坪上的小亭子空着，风把书页吹得哗哗响）' },
  avenue: { art: 'avenue.jpg', label: '江安 · 回宿舍的路', line: '（两排树把路遮成绿色的走廊，落叶踩上去沙沙响）' },
  magnolia: { art: 'magnolia.jpg', label: '江安 · 文科楼路边', line: '（玉兰开得正好，花瓣落在楼前的台阶上）' },
  metroPlatform: { art: 'metro-platform.jpg', label: '地铁 8 号线 · 站台', line: '（8 号线的站台一眼望不到头，显示屏跳着下一班的时间）' },
  metroEscalator: { art: 'metro-escalator.jpg', label: '地铁 8 号线 · 扶梯', line: '（扶梯慢慢往上，你把今天的工牌塞回口袋）' },
  plazaStreet: { art: 'plaza-street.jpg', label: '江安 · 商业街' },
  canteenWest: { art: 'canteen-west.jpg', label: '江安 · 西园食堂' },
  createWelcome: {
    art: 'create-welcome.jpg',
    label: '江安 · 迎新展板',
    line: '（红色的迎新展板立在校门口，白字被太阳照得发亮）',
  },
  gate: { art: 'gate.jpg', label: '江安 · 东门', line: '（东门外的车流一直没停，门柱被晒得发烫）' },
  gateScu: { art: 'gate-scu.jpg', label: '望江 · 北门', line: '（从北门走进望江，抬头就是那块牌匾）' },
};

/**
 * 场景池：同一个行动会从池里挑一张，每次点行动都不完全一样。
 * 键名即 CSS 类名后缀（素材缺失时用对应渐变兜底）。
 */
const SCENES = {
  title: { files: [BG.gateScu] },
  campus: { files: [BG.avenue, BG.magnolia, BG.plaza, BG.plazaStreet, BG.duskRoad, BG.lawn, BG.river] },
  classroom: { files: [BG.classScreen, BG.classSunlit, BG.classEmpty, BG.classPodium, BG.corridor] },
  clubroom: { files: [BG.activityWall, BG.plaza, BG.plazaStreet] },
  track: { files: [BG.field] },
  store: { files: [BG.metroPlatform, BG.metroEscalator] },
  street: { files: [BG.plazaStreet, BG.hotpot, BG.bar] },
  dorm: { files: [BG.avenue, BG.duskRoad] },
  canteen: { files: [BG.canteen, BG.canteenWest] },
  gate: { files: [BG.gate] },
  gym: { files: [BG.gym] },
  river: { files: [BG.river] },
  create: { files: [BG.createWelcome] },
  event: { files: [] },
  libraryHall: { files: [BG.libraryHall] },
  belltower: { files: [BG.belltower] },
  mingyuan: { files: [BG.mingyuan] },
  riverside: { files: [BG.riverside] },
};

/** 行动 → 场景池（决定"点这个行动会去哪儿"）。 */
const ACTION_SCENE = {
  study: 'classroom',
  club: 'clubroom',
  exercise: 'track',
  parttime: 'store',
  socialize: 'street',
  rest: 'dorm',
};

/** 每周开场旁白（按回合序号轮转，保证可复现）。 */
const WEEK_LINES = [
  '（新的一周开始了，去教学楼的路上起了点风）',
  '（早八的教室总有股粉笔灰的味道）',
  '（食堂的窗口排起了长队，你决定先去教室）',
  '（梧桐叶落了一地，踩上去沙沙响）',
  '（图书馆前的台阶被晒得发烫）',
  '（这一周好像会过得很快）',
];

/** 立绘（玩家可选形象）。art 为 true 时读取 ART.charDir + file。 */
const APPEARANCES = [
  {
    id: 'm_short1', name: '短发男生1', gender: '男',
    art: true, file: 'm_short1.webp', c1: '#f3ece3', c2: '#4a3b33',
  },
  {
    id: 'm_short2', name: '短发男生2', gender: '男',
    art: true, file: 'm_short2.webp', c1: '#e8f0fb', c2: '#5f7fa8',
  },
  {
    id: 'm_short3', name: '短发男生3', gender: '男',
    art: true, file: 'm_short3.webp', c1: '#e7ecf6', c2: '#22304a',
  },
  {
    id: 'f_long', name: '长发女生1', gender: '女',
    art: true, file: 'f_long.webp', c1: '#f6f1e8', c2: '#b9a58c',
  },
  {
    id: 'f_long2', name: '长发女生2', gender: '女',
    art: true, file: 'f_long2.webp', c1: '#eef1f4', c2: '#6b7380',
  },
  {
    id: 'f_long3', name: '长发女生3', gender: '女',
    art: true, file: 'f_long3.webp', c1: '#f2f2f4', c2: '#7d8391',
  },
  {
    id: 'f_short1', name: '短发女生1', gender: '女',
    art: true, file: 'f_short1.webp', c1: '#f7efe2', c2: '#c2ab8d',
  },
  {
    id: 'f_short2', name: '短发女生2', gender: '女',
    art: true, file: 'f_short2.webp', c1: '#eaf1fb', c2: '#7f97bb',
  },
  {
    id: 'f_short3', name: '短发女生3', gender: '女',
    art: true, file: 'f_short3.webp', c1: '#e9edf5', c2: '#3d4a63',
  },
];

const DEFAULT_APPEARANCE = APPEARANCES[0].id;

// ---------------------------------------------------------------------------
// 二、API 工厂
// ---------------------------------------------------------------------------

/**
 * 创建 UI 应用。
 * @param {object} ctx { config, callbacks, doc?, appearance? }
 * @returns {object} 视图控制接口
 */
export function createApp(ctx) {
  const config = ctx && ctx.config ? ctx.config : null;
  const callbacks = (ctx && ctx.callbacks) || {};
  const doc =
    (ctx && ctx.doc) ||
    (typeof globalThis !== 'undefined' ? globalThis.document : null);

  let rootEl = null;
  let overlayEl = null;
  let overlayClose = null;
  let overlayStage = null;
  let overlayDismissible = true;
  // 事件层单独记住：事件弹层期间打开面板（存档/关系/回放/菜单/设置）不拆事件层，
  // 面板叠在事件之上，关掉面板回到事件继续选。事件层挂在 .vn-stage 内，HUD 才能压在它上面。
  let eventEl = null;
  let lastState = null;
  // 场景指纹：用来判断这一帧要不要播放「场景切换」动效（不能每次操作都重放）
  let lastSceneSig = '';
  let keysBound = false;
  // 行动选项出现的时刻：用来吃掉「连按空格」里的第二下，避免误触行动
  let choicesArmedAt = 0;
  const CHOICE_ARM_DELAY = 350;
  let typeRaf = null;
  let eventHintEl = null;
  let eventHintTimer = null;

  // UI 内部视图状态（不是 GameState，不参与存档结算）
  const ui = {
    appearanceId: resolveAppearanceId(ctx && ctx.appearance),
    scene: 'campus',
    sceneEntry: null,
    speaker: '',
    text: '',
    effects: [],
    npc: '',
    npcEmotion: 'neutral',
    consumedSeq: 0,
    // 对话框 / 选项框二选一：true 时舞台上只有对话框，点一下关掉才出现选项
    showDialogue: false,
    lastTurn: 0,
    history: [],
    reduceMotion: false,
  };
  let titleSeq = 0;

  // ---------------- 轻量 DOM 构造器 ----------------
  function h(tag, attrs, children) {
    const node = doc.createElement(tag);
    const a = attrs || {};
    for (const key of Object.keys(a)) {
      const val = a[key];
      if (val == null || val === false) continue;
      if (key === 'class') node.className = val;
      else if (key === 'text') node.textContent = val;
      else if (key === 'html') node.innerHTML = val;
      else if (key === 'style') node.setAttribute('style', val);
      else if (key === 'value') {
        node.value = val;
        node.setAttribute('value', val);
      } else if (key === 'selected') node.selected = true;
      else if (key === 'disabled') {
        node.disabled = true;
        node.setAttribute('disabled', 'disabled');
      } else if (key.indexOf('on') === 0 && typeof val === 'function') {
        node.addEventListener(key.slice(2), val);
      } else if (key === 'dataset') {
        for (const dk of Object.keys(val)) node.dataset[dk] = val[dk];
      } else node.setAttribute(key, val);
    }
    const kids = children == null ? [] : Array.isArray(children) ? children : [children];
    for (const c of kids) {
      if (c == null || c === false) continue;
      node.appendChild(
        typeof c === 'string' || typeof c === 'number'
          ? doc.createTextNode(String(c))
          : c
      );
    }
    return node;
  }

  function clearRoot() {
    if (rootEl) rootEl.innerHTML = '';
  }

  function stopTypewriter() {
    if (typeRaf != null && typeof cancelAnimationFrame === 'function') {
      cancelAnimationFrame(typeRaf);
    }
    typeRaf = null;
  }

  /** 从 DOM 上摘掉一层弹窗（parentNode 可能已被整体清空，做兜底） */
  function detachNode(node) {
    if (node && node.parentNode && typeof node.parentNode.removeChild === 'function') {
      node.parentNode.removeChild(node);
    }
  }

  function stageEl() {
    return rootEl && typeof rootEl.querySelector === 'function'
      ? rootEl.querySelector('.vn-stage')
      : null;
  }

  /** 只关面板层（事件层保留）：面板之间互相切换时用，避免把玩家正在选的事件关掉。 */
  function closePanel() {
    if (overlayEl && overlayEl !== eventEl) {
      detachNode(overlayEl);
      overlayEl = eventEl;
      overlayClose = null;
      overlayDismissible = false;
    }
  }

  /**
   * 关闭最上层弹层。
   * - 有面板叠在事件上：只关面板，事件层原样留着继续选；
   * - 没有面板：连事件层一起关（等价于原来的行为）。
   */
  function closeOverlay() {
    if (overlayEl && overlayEl !== eventEl) {
      detachNode(overlayEl);
      overlayEl = eventEl;
      overlayClose = null;
      overlayDismissible = false;   // 事件层不能被 Esc / 点空白误关，否则事件选项就回不来了
      return;
    }
    closeAllOverlays();
  }

  /** 一次关掉所有弹层（事件 + 面板），换局 / 重绘 / 回标题前用 */
  function closeAllOverlays() {
    stopTypewriter();
    if (overlayClose) {
      try {
        overlayClose();
      } catch (_) {
        /* 关闭钩子异常不影响后续渲染 */
      }
    }
    overlayClose = null;
    if (overlayEl && overlayEl !== eventEl) detachNode(overlayEl);
    detachNode(eventEl);
    overlayEl = null;
    eventEl = null;
    overlayDismissible = true;
    if (overlayStage && overlayStage.classList) {
      overlayStage.classList.remove('is-event');
      overlayStage = null;
    }
  }

  /** 事件弹层期间，把舞台上的行动按钮压暗，避免两层选项互相干扰。 */
  function markStageEvent(on) {
    const stage = stageEl();
    if (!stage || !stage.classList) return;
    if (on) {
      stage.classList.add('is-event');
      overlayStage = stage;
    } else {
      stage.classList.remove('is-event');
      overlayStage = null;
    }
  }

  /**
   * 挂一层弹窗。
   * - opts.event = true：事件层，挂进 .vn-stage（HUD 的 z-index 才能压过它）；
   * - 普通面板：挂在 rootEl 上、叠在事件层之上；只替换上一个面板，不动事件层。
   */
  function mountOverlay(node, onClose, dismissible, opts) {
    const asEvent = !!(opts && opts.event);
    if (asEvent) {
      // 新事件顶掉旧事件层，避免两层事件叠在一起
      if (eventEl && eventEl !== node) detachNode(eventEl);
      eventEl = node;
      overlayEl = node;
      overlayClose = onClose || null;
      overlayDismissible = dismissible !== false;
      const stage = stageEl();
      if (stage) stage.appendChild(node);
      else if (rootEl) rootEl.appendChild(node);
      return;
    }
    // 面板：同一时刻只保留一层面板，但事件层保留在下面
    if (overlayEl && overlayEl !== eventEl) detachNode(overlayEl);
    overlayEl = node;
    overlayClose = onClose || null;
    overlayDismissible = dismissible !== false;
    if (rootEl) rootEl.appendChild(node);
  }

  // ---------------- 配置查询（只读数据查找，非 import） ----------------
  function listOf(group) {
    return (config && config[group] && Array.isArray(config[group].list))
      ? config[group].list
      : [];
  }

  function findAction(actionId) {
    return listOf('actions').find((a) => a.id === actionId) || null;
  }

  function findEventById(id) {
    const ev = config && config.events;
    if (!ev) return null;
    const all = [].concat(ev.fixed || [], ev.random || []);
    return all.find((e) => e.id === id) || null;
  }

  // ---------------- 角色（v2.1）：静态表只读，好感读 state ----------------
  function allEvents() {
    const ev = config && config.events;
    if (!ev) return [];
    return [].concat(ev.fixed || [], ev.random || []);
  }

  function charactersList() {
    return listOf('characters').filter((c) => c && typeof c.id === 'string');
  }

  function findCharacter(charId) {
    if (!charId) return null;
    return charactersList().find((c) => c.id === charId) || null;
  }

  /** 该角色在剧情里出现过几次（关系面板的「片段」计数）。 */
  function eventsOfCharacter(charId) {
    if (!charId) return 0;
    return allEvents().filter((e) => e && e.charId === charId).length;
  }

  /** 事件立绘：有图用图，没图画剪影卡（配角占位）。variant='stage' 时站在左下（替换玩家立绘位）。 */
  function npcLayer(charId, emotion, variant) {
    const ch = findCharacter(charId);
    if (!ch) return null;
    const file = (ch.portrait && ch.portrait.file) || '';
    const silhouette = !file || (ch.portrait && ch.portrait.silhouette);
    // cutout：透明底立绘，直接贴到场景上（不套白卡、不裁底、不画名牌）
    const cutout = !silhouette && !!(ch.portrait && ch.portrait.cutout);
    const emo = emotion || 'neutral';
    const art = silhouette
      ? null
      : h('div', {
          class: 'vn-npc__art',
          style: 'background-image:url("' + file + '")',
        });
    const mods = (silhouette ? ' vn-npc--silhouette' : '')
      + (cutout ? ' vn-npc--cutout' : '')
      + (variant === 'stage' ? ' vn-npc--stage' : '');
    return h('div', {
      class: 'vn-npc vn-npc--' + emo + mods,
      'aria-hidden': 'true',
    }, [
      h('div', { class: 'vn-npc__card' }, [
        art,
        silhouette
          ? h('div', { class: 'vn-npc__silhouette' }, [
              h('span', { class: 'vn-npc__initial' }, [String(ch.name || '?').slice(0, 1)]),
            ])
          : null,
        cutout ? null : h('div', { class: 'vn-npc__plate' }, [String(ch.name || '')]),
      ]),
    ]);
  }

  function findCollege(id) {
    return listOf('colleges').find((c) => c.id === id) || null;
  }

  function findCollegeName(id) {
    const c = findCollege(id);
    return c ? c.name : id || '';
  }

  function findTagName(id) {
    const t = listOf('tags').find((x) => x.id === id);
    return t ? t.name : id || '';
  }

  /** 标签的属性修正（按 ATTRIBUTE_META 顺序，过滤 0）。兼容 modifiers.attributes 与扁平写法。 */
  function tagMods(tag) {
    const m = (tag && tag.modifiers && (tag.modifiers.attributes || tag.modifiers)) || {};
    const out = [];
    for (const meta of ATTRIBUTE_META) {
      const delta = Number(m[meta.key]);
      if (Number.isFinite(delta) && delta !== 0) {
        out.push({ key: meta.key, name: meta.name, icon: meta.icon, delta });
      }
    }
    return out;
  }

  /** 已选标签的修正合计（「属性合计」一行与右侧预览用）。 */
  function selectedTagMods(ids) {
    const sum = {};
    for (const id of ids || []) {
      const tag = listOf('tags').find((t) => t.id === id);
      for (const d of tagMods(tag)) sum[d.key] = (sum[d.key] || 0) + d.delta;
    }
    return sum;
  }

  /** 「学识 +3 · 健康 -2」；无修正返回空串。 */
  function tagModsText(mods) {
    const parts = [];
    for (const meta of ATTRIBUTE_META) {
      const v = Number(mods[meta.key]);
      if (Number.isFinite(v) && v !== 0) parts.push(meta.name + (v > 0 ? '+' : '') + v);
    }
    return parts.join(' · ');
  }

  function balanceOf(key, fallback) {
    const b = (config && config.balance) || {};
    return Number.isFinite(b[key]) ? b[key] : fallback;
  }

  // ---------------- 立绘 / 场景辅助 ----------------
  function resolveAppearanceId(id) {
    if (typeof id === 'string' && APPEARANCES.some((a) => a.id === id)) return id;
    return DEFAULT_APPEARANCE;
  }

  function findAppearance(id) {
    return APPEARANCES.find((a) => a.id === resolveAppearanceId(id)) || APPEARANCES[0];
  }

  function defaultAppearanceFor(gender) {
    const hit = APPEARANCES.find((a) => a.gender === gender);
    return hit ? hit.id : DEFAULT_APPEARANCE;
  }

  function sceneKeyOf(key) {
    return Object.prototype.hasOwnProperty.call(SCENES, key) ? key : 'campus';
  }

  function scenePool(key) {
    const scene = SCENES[sceneKeyOf(key)];
    return scene && Array.isArray(scene.files) ? scene.files : [];
  }

  /**
   * 确定性挑图：同一个 (场景, 回合, 序号) 永远落到同一张，便于复现与测试。
   * 实现是 FNV-1a 哈希取模，不依赖任何随机源。
   */
  function hashPick(text, len) {
    let h = 2166136261;
    for (let i = 0; i < text.length; i++) {
      h ^= text.charCodeAt(i);
      h = (h * 16777619) >>> 0;
    }
    return len > 0 ? h % len : 0;
  }

  /**
   * 确定性挑图：回合决定起始偏移、行为序号决定步进，
   * 因此「同一回合连续点同一个行动」必定逐张轮换，不同回合起始点又不同，
   * 既不会连续撞图，也能完全复现（不依赖任何随机源）。
   */
  function pickScene(key, turn, seq) {
    const k = sceneKeyOf(key);
    const all = scenePool(k);
    if (!all.length) return null;
    // 可选时间条件：
    //   minTurn / maxTurn        周区间
    //   oddSemester              只在「上学期」（第 1/3/5/7 学期）
    //   oddSemesterFirstWeek     只在各个「上学期」的第一周（第 1/11/21/31 周）
    const t = Number(turn) || 0;
    const months = balanceOf('monthsPerSemester', 5) || 5;
    const sem = Math.ceil(t / months) || 1;
    const weekInSem = ((Math.max(1, t) - 1) % months) + 1;
    const isOddSem = sem % 2 === 1;
    const pool = all.filter((e) => {
      if (e.minTurn != null && t < e.minTurn) return false;
      if (e.maxTurn != null && t > e.maxTurn) return false;
      if (e.oddSemester && !isOddSem) return false;
      if (e.oddSemesterFirstWeek && !(isOddSem && weekInSem === 1)) return false;
      return true;
    });
    const list = pool.length ? pool : all;
    const offset = hashPick(k + '|' + turn, list.length);
    return list[(offset + (Number(seq) || 0)) % list.length];
  }

  function sceneArtStyle(entry) {
    if (!ART.enabled || !entry || !entry.art) return null;
    return 'background-image:url("' + ART.bgDir + entry.art + '")';
  }

  function spriteArtStyle(appearance) {
    if (!ART.enabled || !appearance || !appearance.art || !appearance.file) return null;
    return 'background-image:url("' + ART.charDir + appearance.file + '")';
  }

  // ---------------- 文本格式化 ----------------
  function effectChips(effects) {
    const out = [];
    const attrs = (effects && effects.attributes) || {};
    for (const meta of ATTRIBUTE_META) {
      const delta = Number(attrs[meta.key]);
      if (!Number.isFinite(delta) || delta === 0) continue;
      out.push({
        text: meta.icon + ' ' + meta.name + ' ' + (delta > 0 ? '+' : '-') + Math.abs(delta),
        kind: delta > 0 ? 'up' : 'down',
      });
    }
    return out;
  }

  /** 属性变化 → 标签（事件结算用；delta 形如 {health:1, money:-5}） */
  function deltaChips(delta) {
    const out = [];
    const d = delta || {};
    for (const meta of ATTRIBUTE_META) {
      const v = Number(d[meta.key]);
      if (!Number.isFinite(v) || v === 0) continue;
      out.push({
        text: meta.icon + ' ' + meta.name + ' ' + (v > 0 ? '+' : '-') + Math.abs(v),
        kind: v > 0 ? 'up' : 'down',
      });
    }
    return out;
  }

  /** 好感变化 → 标签（relationDelta 形如 [{charId,name,delta}]） */
  function relationChips(list) {
    return (Array.isArray(list) ? list : [])
      .filter((x) => x && Number.isFinite(Number(x.delta)) && Number(x.delta) !== 0)
      .map((x) => ({
        // 用 emoji 爱心（系统 emoji 字体渲染），别再用 ♡ —— 那是正文字体里的字符，和旁边的数字不搭
        text: '💗 ' + (x.name || x.charId || '') + ' ' + (Number(x.delta) > 0 ? '+' : '') + Number(x.delta),
        kind: Number(x.delta) > 0 ? 'up' : 'down',
      }));
  }

  /**
   * 引擎会把实际数值变化拼在结果正文后面（「… ｜ 效果：林予 好感+6，健康+1」），
   * 那是给 state.log 用的；对话框里改用下面的标签行呈现，正文只留叙述。
   */
  function stripEffectSuffix(text) {
    return String(text || '').replace(/\s*[｜|]\s*效果：[\s\S]*$/, '').trim();
  }

  function semesterLabel(turn) {
    const perSemester = balanceOf('monthsPerSemester', 5);
    const total = Math.max(1, Math.ceil(Number(turn) / perSemester));
    const yearLabel = '大' + ['一', '二', '三', '四'][Math.min(3, Math.floor((total - 1) / 2))];
    const term = total % 2 === 1 ? '上' : '下';
    return yearLabel + term + ' · 第' + total + '学期';
  }

  /**
   * 当前回合的"季节"。一个学年 10 个回合 = 上学期(9~1月) + 下学期(2~6月)：
   * 9/10/11 月=秋，12/1/2 月=冬，3/4/5 月=春，6 月=夏（7~8 月放暑假不在校）。
   */
  const SEASON_CYCLE = ['秋', '秋', '秋', '冬', '冬', '冬', '春', '春', '春', '夏'];

  function seasonOf(turn) {
    const t = Math.max(1, Number(turn) || 1);
    return SEASON_CYCLE[(t - 1) % SEASON_CYCLE.length];
  }

  /** 季节 → 主题键（CSS 里 [data-season="..."] 覆盖强调色阶） */
  const SEASON_THEME = { 春: 'spring', 夏: 'summer', 秋: 'autumn', 冬: 'winter' };

  function applySeasonTheme(turn) {
    if (!rootEl || !rootEl.dataset) return;
    const key = SEASON_THEME[seasonOf(turn)];
    if (key) rootEl.dataset.season = key;
    else delete rootEl.dataset.season;
  }

  /** 标题页 / 创建角色：回到红白黑，不吃季节配色 */
  function clearSeasonTheme() {
    if (rootEl && rootEl.dataset) delete rootEl.dataset.season;
  }

  function weekLine(turn) {
    const i = Math.max(0, (Number(turn) || 1) - 1) % WEEK_LINES.length;
    return WEEK_LINES[i];
  }

  // ---------------- 打字机 ----------------
  function prefersReducedMotion() {
    if (typeof matchMedia !== 'function') return false;
    try {
      return !!matchMedia('(prefers-reduced-motion: reduce)').matches;
    } catch (_) {
      return false;
    }
  }

  function syncMotionPreference() {
    const root = doc && doc.documentElement;
    if (root && root.classList && typeof root.classList.contains === 'function') {
      if (root.classList.contains('reduce-motion')) ui.reduceMotion = true;
    }
  }

  function typeText(node, full) {
    stopTypewriter();
    if (!node) return;
    syncMotionPreference();
    const text = full == null ? '' : String(full);
    if (!text) {
      node.textContent = '';
      return;
    }
    const canAnimate =
      typeof requestAnimationFrame === 'function' &&
      typeof cancelAnimationFrame === 'function' &&
      !ui.reduceMotion &&
      !prefersReducedMotion();
    if (!canAnimate) {
      node.textContent = text;
      return;
    }
    node.textContent = '';
    let i = 0;
    const step = () => {
      i = Math.min(text.length, i + 2);
      node.textContent = text.slice(0, i);
      if (i < text.length) {
        typeRaf = requestAnimationFrame(step);
      } else {
        typeRaf = null;
      }
    };
    typeRaf = requestAnimationFrame(step);
  }

  // ---------------- 通用组件 ----------------
  function bgLayer(key, entry) {
    const k = sceneKeyOf(key);
    const picked = entry || pickScene(k, 0, 0);
    return h('div', { class: 'vn-bg vn-scene--' + k }, [
      h('div', { class: 'vn-bg__paint' }),
      h('div', { class: 'vn-bg__art', style: sceneArtStyle(picked) }),
      h('div', { class: 'vn-bg__veil' }),
    ]);
  }

  function spriteLayer(appearance) {
    const app = appearance || findAppearance(ui.appearanceId);
    const art = spriteArtStyle(app);
    const tint =
      'background:linear-gradient(180deg,' + app.c1 + ' 0%,' + app.c2 + ' 100%)';
    return h('div', { class: 'vn-sprite' + (art ? '' : ' vn-sprite--empty'), title: app.name }, [
      h('div', { class: 'vn-sprite__glow' }),
      art
        ? h('div', { class: 'vn-sprite__art', style: art })
        : h('div', { class: 'vn-sprite__frame' }, [
            h('span', { class: 'vn-sprite__tint', style: tint }),
            h('span', { class: 'vn-sprite__hint' }, ['立绘位']),
            h('span', { class: 'vn-sprite__name' }, [app.name]),
          ]),
    ]);
  }

  function apDots(ap, apMax) {
    return h(
      'span',
      { class: 'vn-aps' },
      Array.from({ length: Math.max(0, apMax) }, (_, i) =>
        h('i', { class: 'vn-ap' + (i < ap ? ' is-on' : '') })
      )
    );
  }

  function hud(state, view) {
    const maxTurn = balanceOf('turns', 40);
    const apMax = balanceOf('actionPointsPerTurn', 4);
    const player = state.player || {};
    const hudLoc = eventPlaceLoc(state) || locationOf(state);
    const line = view && view.line;
    // 每周固定规则 / 社交惩罚的提醒（按危险程度取第一条）
    // 吃饭提示已下线：现在是「连续两周（8 个行动点）没吃饭」才在结算后扣血，不再用 HUD 常驻提醒
    const money = Number(player.attributes && player.attributes.money) || 0;
    const knowledge = Number(player.attributes && player.attributes.knowledge) || 0;
    const health = Number(player.attributes && player.attributes.health) || 0;
    const social = Number(player.attributes && player.attributes.social) || 0;
    const socialRules = (config && config.balance && config.balance.socialRules) || null;
    const socialLow = socialRules && socialRules.scarcity
      ? Number(socialRules.scarcity.below) : 20;
    const socialWarn = socialRules && socialRules.affinity
      ? Number(socialRules.affinity.below) : 30;
    const weeklyWarn = knowledge <= 5
      ? '📖 学识 ' + knowledge + ' · 归零即退学'
      : health <= 0
      ? '💔 健康 0 · 只能做加健康的活动'
      : (Number.isFinite(socialLow) && social < socialLow)
      ? '💬 社交 ' + social + ' · 见不到可攻略角色'
      : money < 0
      ? '💰 钱包见底 · 这周只能兼职'
      : (Number.isFinite(socialWarn) && social < socialWarn)
      ? '💬 社交 ' + social + ' · 角色好感 −' + ((socialRules.affinity && socialRules.affinity.penalty) || 20)
      : '';
    return h('div', { class: 'vn-hud' }, [
      h('div', { class: 'vn-hud__group' }, [
        h('span', { class: 'vn-chip vn-chip--gold' }, [
          '第 ' + state.turn + ' / ' + maxTurn + ' 周',
        ]),
        h('span', { class: 'vn-chip' }, [semesterLabel(state.turn)]),
        h('span', { class: 'vn-chip vn-chip--glass' }, [
          h('span', { class: 'vn-chip__k' }, ['行动点']),
          apDots(state.actionPoints, apMax),
        ]),
        weeklyWarn
          ? h('span', { class: 'vn-chip vn-chip--warn', title: '每周固定规则提醒' }, [weeklyWarn])
          : null,
        line
          ? h('span', { class: 'vn-chip vn-chip--line', title: line.name }, [
              '◆ ' + line.name + ' · ' + line.step + '/' + line.total,
            ])
          : null,
      ]),
      h('div', { class: 'vn-hud__group' }, [
        !hudLoc ? null : h('button', {
          class: 'vn-loc vn-loc--btn',
          type: 'button',
          title: '切换地点（不消耗行动点，本周行动点用完前可用）',
          onclick: () => {
            if (callbacks.onOpenMap) callbacks.onOpenMap();
            else showMap();
          },
        }, ['◆ ' + (function () {
          if (hudLoc) return hudLoc.name;
          return ui.sceneEntry ? ui.sceneEntry.label : '校园';
        })()]),
        h('button', {
          class: 'vn-icon vn-icon--rel',
          title: '关系',
          'aria-label': '查看关系',
          onclick: () => showRelations(),
        }, ['💗']),
        h('button', {
          class: 'vn-icon vn-icon--save',
          title: '保存进度',
          'aria-label': '保存进度',
          onclick: () => {
            if (callbacks.onSave) callbacks.onSave();
          },
        }, ['💾']),
        h('button', {
          class: 'vn-icon vn-icon--book',
          title: '剧情回放',
          'aria-label': '剧情回放',
          onclick: () => showBacklog(),
        }, ['📖']),
        h('button', {
          class: 'vn-icon vn-icon--menu',
          title: '菜单',
          'aria-label': '打开菜单',
          onclick: () => openMenu(),
        }, ['≡']),
      ]),
      h('button', {
        class: 'vn-hud__name',
        type: 'button',
        title: '查看角色信息',
        'aria-label': '查看角色信息',
        onclick: () => showProfile(),
      }, [
        h('span', {
          class: 'vn-hud__avatar',
          'data-tip': '第 ' + state.turn + ' 周 · ' + seasonOf(state.turn),
        }, [seasonOf(state.turn)]),
        h('span', {}, [player.name || '无名']),
        h('small', {}, [findCollegeName(player.collegeId)]),
        h('span', { class: 'vn-hud__more' }, ['›']),
      ]),
    ]);
  }

  function dismissDialogue() {
    ui.showDialogue = false;
    if (callbacks.onDialogueDone) callbacks.onDialogueDone();
    else if (lastState) render(lastState, {});
  }

  /** 打字机还没打完时，第一下点击先补全，第二下才关对话框 */
  function dialogueContinue(body, full) {
    if (typeRaf != null) {
      stopTypewriter();
      if (body) body.textContent = full == null ? '' : String(full);
      return;
    }
    dismissDialogue();
  }

  function dialogueBox(speaker, text, effects) {
    const body = h('p', { class: 'vn-text' });
    typeText(body, text || '');
    const chips = (effects && effects.length)
      ? h('div', { class: 'vn-effects' }, effects.map((c) =>
          h('span', { class: 'vn-effect vn-effect--' + c.kind }, [c.text])
        ))
      : null;
    const onNext = () => dialogueContinue(body, text);
    return h('div', {
      class: 'vn-dialogue is-clickable',
      onclick: onNext,
    }, [
      h('div', { class: 'vn-dialogue__box' }, [
        speaker ? h('div', { class: 'vn-speaker' }, [speaker]) : null,
        body,
        chips,
      ]),
      h('div', { class: 'vn-next', title: '点击或按空格继续' }, ['▼']),
    ]);  }

  function lockReason(action, av) {
    if (!av || av.ok) return '';
    if (av.reason === 'AP') return '行动点不足';
    if (av.reason === 'health') return '需要健康 ≥ ' + (action.requiresHealth || 0);
    if (av.reason === 'zero_health') return '健康 0，只能做「加健康」的活动';
    if (av.reason === 'broke') return '钱包见底了，只能去兼职';
    if (av.reason === 'unknown_action') return '未知行动';
    return '当前不可用';
  }

  /** 记录指针进入卡片的位置（百分比），让填充从鼠标处扩散 */
  function trackPointer(e) {
    const el = e && e.currentTarget;
    if (!el || typeof el.getBoundingClientRect !== 'function') return;
    const r = el.getBoundingClientRect();
    if (!r || !r.width || !r.height) return;
    const x = ((e.clientX - r.left) / r.width) * 100;
    const y = ((e.clientY - r.top) / r.height) * 100;
    const clamp = (v) => Math.max(0, Math.min(100, v));
    el.style.setProperty('--mx', clamp(x).toFixed(1) + '%');
    el.style.setProperty('--my', clamp(y).toFixed(1) + '%');
  }

  function choiceButton(opts) {
    return h('button', {
      class:
        'vn-choice' +
        (opts.variant ? ' vn-choice--' + opts.variant : '') +
        (opts.locked ? ' is-locked' : ''),
      style: '--i:' + (Number.isFinite(opts.index) ? opts.index : 0),
      /* 只在进入卡片那一刻定起点；移动中改写会让填充「重启」第二次 */
      onpointerenter: (e) => {
        trackPointer(e);
        if (opts.onEnter) opts.onEnter();
      },
      onpointerleave: () => {
        if (opts.onLeave) opts.onLeave();
      },
      onpointerdown: trackPointer,
      disabled: !!opts.locked,
      title: opts.title || '',
      // 标记「空格可以执行的那一项」；样式里挂一个「空格」小胶囊做提示
      'data-key': opts.spaceKey ? 'space' : null,
      onclick: () => {
        if (!opts.locked && opts.onClick) opts.onClick();
      },
    }, [
      h('span', { class: 'vn-choice__label' }, [opts.label]),
      opts.meta ? h('span', { class: 'vn-choice__meta' }, [opts.meta]) : null,
    ]);
  }

  /** 当前地点（config/locations.json）；没有配置时返回 null（不限制地点） */
  function locationOf(state) {
    const list = listOf('locations');
    if (!list.length) return null;
    const id = state && state.player ? state.player.location : null;
    if (!id) return null;   // 本回合还没选地点 → 停在地图界面
    return list.find((l) => l.id === id) || list.find((l) => l.id === 'dorm') || null;
  }

  /**
   * 事件背景按事件写明的地点走：事件是「切到那个地方演的一幕」，
   * 不要求玩家本人已经站在那儿（固定事件、异地剧情都能对上画面）。
   */
  function eventPlaceLoc(state) {
    const pending = state && state.pendingEvent;
    if (!pending || !pending.eventId) return null;
    const def = findEventById(pending.eventId);
    if (!def || !Array.isArray(def.place) || !def.place.length) return null;
    const list = listOf('locations');
    if (!list.length) return null;
    const here = locationOf(state);
    const id = here && def.place.indexOf(here.id) >= 0
      ? here.id
      : (def.place.find((pid) => {
          const l = list.find((x) => x.id === pid);
          return !!(l && here && l.campus && here.campus && l.campus === here.campus);
        }) || def.place[0]);
    return list.find((l) => l.id === id) || null;
  }

  /**
   * 事件文本 → 背景图关键词匹配：同一个地点池里，文本提到火锅就出火锅店，
   * 提到奶茶/商业街就出商业街，避免「文字写食堂、图却是酒吧」。
   */
  const BG_HINTS = {
    'hotpot.jpg': ['火锅', '牛油', '锅底', '涮'],
    'bar-live.jpg': ['酒吧', '驻唱', '麦克风', 'livehouse'],
    'plaza-street.jpg': ['商业街', '奶茶', '小吃', '店铺', '买东西'],
    'plaza-flowerbed.jpg': ['活动中心', '花坛', '共享单车', '广场', '招新', '摊位'],
    'canteen.jpg': ['食堂', '餐盘', '打饭', '窗口', '饭菜'],
    'canteen-west.jpg': ['西园'],
    'field-track.jpg': ['跑道', '足球', '操场', '体育场', '看台'],
    'gym-badminton.jpg': ['体育馆', '羽毛球', '球馆', '球拍'],
    'classroom-screen.jpg': ['投影', '新同学', '第一节课'],
    'classroom-sunlit.jpg': ['午后', '阳光'],
    'classroom-empty.jpg': ['空教室'],
    'classroom-podium.jpg': ['讲台', '讲义', '点名'],
    'corridor.jpg': ['走廊'],
    'avenue.jpg': ['回宿舍', '林荫', '落叶', '宿舍楼'],
    'dusk-road.jpg': ['路灯', '环行大道'],
    'river-bridge.jpg': ['长桥', '桥栏', '江安河'],
    'lawn-pavilion.jpg': ['亭子', '草坪'],
    'library-hall.jpg': ['长廊', '书架', '图书馆'],
    'library.jpg': ['图书馆', '台阶', '幕墙'],
    'belltower.jpg': ['钟楼', '不高山'],
    'riverside-hall.jpg': ['文科楼', '临水'],
    'gate.jpg': ['校门', '东门', '门柱'],
    'gate-scu.jpg': ['北门', '望江'],
    'magnolia.jpg': ['玉兰'],
    'activity-wall.jpg': ['展板', '活动室'],
    'metro-platform.jpg': ['地铁', '站台'],
    'metro-escalator.jpg': ['扶梯'],
  };

  function eventTextOf(def) {
    if (!def) return '';
    return [def.text || '', def.name || '']
      .concat((def.lines || []).map((l) => (l && l.text) || ''))
      .join(' ');
  }

  /** 在事件对应地点的场景池里，按事件文本挑最贴的一张。 */
  function pickEventScene(loc, def, turn) {
    const pool = loc && loc.scene ? scenePool(loc.scene) : [];
    if (!pool.length) return pickScene(loc && loc.scene, turn, 0);
    const text = eventTextOf(def);
    let best = pool[0];
    let bestScore = -1;
    for (const entry of pool) {
      const hints = BG_HINTS[entry.art] || [];
      const score = hints.reduce((n, w) => n + (text.indexOf(w) >= 0 ? 1 : 0), 0);
      if (score > bestScore) {
        best = entry;
        bestScore = score;
      }
    }
    return best;
  }

  /** 当前地点可做的行动；没有地点配置时返回全部 */
  function actionsHere(state) {
    const all = listOf('actions');
    const loc = locationOf(state);
    if (!loc || !Array.isArray(loc.activities) || !loc.activities.length) return all;
    const labels = (loc && loc.activityLabels) || null;
    return all.filter((a) => loc.activities.indexOf(a.id) >= 0).map((a) => {
      const label = labels && labels[a.id];
      return label ? Object.assign({}, a, { name: label }) : a;
    });
  }

  function actionChoices(state, availability) {
    const actions = actionsHere(state);
    const apLeft = Number(state.actionPoints) || 0;
    const items = [];
    let spaced = false;   // 只给「第一个可用行动」挂空格提示
    for (let i = 0; i < actions.length; i += 1) {
      const a = actions[i];
      const av = (availability && availability[a.id]) || { ok: true };
      const locked = !av.ok;
      const chips = effectChips(a.effects);
      const meta = locked
        ? lockReason(a, av)
        : (chips.length ? chips.map((c) => c.text).join(' · ') : '消耗 ' + (a.cost != null ? a.cost : 0) + ' 行动点');
      const spaceKey = !locked && !spaced;
      if (spaceKey) spaced = true;
      items.push(
        choiceButton({
          label: a.name || a.id,
          meta: meta,
          locked: locked,
          index: i,
          spaceKey: spaceKey,
          title: a.desc || a.name || a.id,
          onClick: () => {
            if (callbacks.onAction) callbacks.onAction(a.id);
          },
        })
      );
    }
    if (apLeft <= 0) {
      items.length = 0;
      items.push(
        choiceButton({
          label: NEXT_WEEK_TEXT,
          meta: '行动点已用完',
          variant: 'gold',
          spaceKey: true,
          onClick: () => {
            if (callbacks.onAdvance) callbacks.onAdvance();
          },
        })
      );
    }
    return h('div', { class: 'vn-choices' }, items);
  }

  // ---------------- 主视图 ----------------
  function syncDialogue(state, view, freshState) {
    const player = state.player || {};
    // 换了 state 对象（新开一局 / 读档 / 导入）：上一局的立绘、好感标签不能带到这一局
    if (freshState) {
      ui.npc = '';
      ui.effects = [];
    }
    if (view && view.moved) {
      ui.speaker = view.moved.name || '校园';
      ui.text = view.moved.line || '（四处看了看）';
      ui.effects = [];
      ui.npc = '';   // 换地点后回到「我」的画面
      ui.showDialogue = true;
      ui.history.push({ who: ui.speaker, text: ui.text });
      return;
    }
    const seq = view && Number.isFinite(view.actionSeq) ? view.actionSeq : 0;
    const actionId = view && view.actionId;
    const eventResult = view && view.eventResult;

    if (eventResult) {
      // 事件选项结算：正文里的「｜ 效果：…」是给日志用的，对白里换成下面的标签行，
      // 属性变化与好感变化分别用 ▲/▼ 标签呈现，避免同一句话里重复一堆数字
      const def = findEventById(eventResult.eventId) || {};
      // 结算正文是叙述「你……他/她……」的旁白，不是事件名或角色名说的话，
      // 名牌固定为「旁白」，避免出现「林予」说「你刚开口就有点后悔」这类主语错配
      ui.speaker = '旁白';
      ui.text = stripEffectSuffix(eventResult.text) || '（这件事就这样过去了）';
      ui.effects = relationChips(eventResult.relationDelta).concat(deltaChips(eventResult.delta));
      // 事件带角色（或选项本身带角色，如迎新晚会选人）→ 左侧立绘仍换成对方，名牌保持旁白
      const who = eventResult.charId || def.charId || '';
      if (who) {
        ui.npc = who;
      }
      ui.showDialogue = true;
      ui.history.push({ who: ui.speaker, text: ui.text });
    } else if (actionId && seq && seq !== ui.consumedSeq) {
      ui.consumedSeq = seq;
      const loc = locationOf(state);
      ui.scene = (loc && loc.scene) || ACTION_SCENE[actionId] || ui.scene;
      ui.sceneEntry = pickScene(ui.scene, state.turn, seq);
      const action = findAction(actionId);
      const text = (ui.sceneEntry && ui.sceneEntry.line) || '（时间悄悄过去了）';
      ui.speaker = player.name || '你';
      ui.text = text;
      ui.effects = [];
      ui.npc = '';   // 行动时收起对方立绘，回到「我」的画面
      ui.showDialogue = true;
      ui.history.push({ who: ui.speaker, text: text });
    } else if (state.turn !== ui.lastTurn) {
      // 新开一局（换了 state 对象）也按「第一回合」处理，别显示上一局的周提示
      const first = ui.lastTurn === 0 || !!freshState;
      ui.lastTurn = state.turn;
      ui.scene = 'campus';
      ui.sceneEntry = pickScene('campus', state.turn, 0);
      ui.speaker = '旁白';
      ui.text = first
        ? (state.turn > 1
            ? '（第 ' + state.turn + ' 周，故事继续）'
            : '（拖着行李箱走进校门，「川大」两个字在阳光下发亮）')
        : weekLine(state.turn);
      ui.effects = [];
      ui.npc = '';
      ui.showDialogue = true;
      ui.history.push({ who: ui.speaker, text: ui.text });
    } else if (freshState) {
      // 读档 / 导入到同一回合：不换旁白也得把舞台重置，否则会停在上一条对白上
      ui.speaker = '旁白';
      ui.text = '（回到第 ' + state.turn + ' 周'
        + ((locationOf(state) && locationOf(state).name) ? ' · ' + locationOf(state).name : '') + '）';
      ui.effects = [];
      ui.npc = '';
      ui.showDialogue = true;
      ui.history.push({ who: ui.speaker, text: ui.text });
    }
    if (ui.history.length > 200) ui.history.splice(0, ui.history.length - 200);
  }

  function applyStateAppearance(state) {
    const chosen = state && state.player && state.player.appearance;
    if (typeof chosen === 'string' && chosen) {
      ui.appearanceId = resolveAppearanceId(chosen);
    }
  }

  function render(state, view) {
    if (!state || !rootEl) return;
    // 同一个 state 对象重绘时（例如事件期间改了设置面板），事件层要留在原地：
    // 先把它摘下来，重绘完再挂回舞台，避免玩家选到一半事件弹窗消失。
    const keepEvent = (eventEl && state === lastState && state.pendingEvent
      && eventEl.__eventId === state.pendingEvent.eventId) ? eventEl : null;
    if (keepEvent) detachNode(keepEvent);
    closeAllOverlays();
    stopTypewriter();
    clearRoot();
    // state 换了个对象 = 新开一局 / 读档 / 导入存档（行动与推进都改同一个对象）
    const freshState = state !== lastState;
    lastState = state;
    applyStateAppearance(state);
    syncDialogue(state, view || {}, freshState);
    const v = view || {};
    const appearance = findAppearance(ui.appearanceId);

    applySeasonTheme(state.turn);

    // 场景跟随所在地点；有未结算事件且事件写明地点时，画面切到事件地点
    const evLoc = eventPlaceLoc(state);
    const evDef = evLoc ? findEventById(state.pendingEvent.eventId) : null;
    const hereLoc = evLoc || locationOf(state);
    if (evLoc) {
      ui.scene = evLoc.scene;
      ui.sceneEntry = pickEventScene(evLoc, evDef, state.turn);
    } else if (hereLoc && hereLoc.scene && ui.scene !== hereLoc.scene) {
      ui.scene = hereLoc.scene;
      ui.sceneEntry = pickScene(hereLoc.scene, state.turn, 0);
    }
    const sceneSig = String(ui.scene) + '|' + ((ui.sceneEntry && ui.sceneEntry.file) || '');
    const sceneChanged = sceneSig !== lastSceneSig;
    lastSceneSig = sceneSig;

    const onMap = !hereLoc;
    // 这一帧出现行动选项了吗？（对白压住选项时不算）—— 键盘要用这个时间做「防连按」
    choicesArmedAt = (!onMap && !ui.showDialogue) ? Date.now() : 0;
    // 事件结算后左侧立绘换成「对方」；没有事件时是自己的立绘
    const who = ui.npc ? npcLayer(ui.npc, ui.npcEmotion, 'stage') : null;
    rootEl.appendChild(
      h('div', {
        class: 'vn-stage'
          + (sceneChanged ? ' is-scene-change' : '')
          + (onMap ? ' vn-stage--map' : ''),
      }, onMap
        // 地图界面默认只有地图与 HUD；只有「事件结算结果」播报期间才带出立绘与对话框，
        // 对话一关（回到选地点）立绘要跟着消失，不然人物会留在图上
        ? [mapStage(state), ui.showDialogue ? who : null, hud(state, v),
           ui.showDialogue ? dialogueBox(ui.speaker, ui.text, ui.effects) : null]
        : [
            bgLayer(ui.scene, ui.sceneEntry),
            who || spriteLayer(appearance),
            hud(state, v),
            // 对话框与选项框不同时出现：先出对话框，点掉之后才轮到选项
            ui.showDialogue
              ? dialogueBox(ui.speaker, ui.text, ui.effects)
              : actionChoices(state, v.availability),
          ])
    );
    // 事件层重新挂回舞台（面板已在上面关掉，玩家继续做选择）
    if (keepEvent) {
      const stage = stageEl();
      if (stage) stage.appendChild(keepEvent);
      else rootEl.appendChild(keepEvent);
      eventEl = keepEvent;
      overlayEl = keepEvent;
      overlayClose = null;
      overlayDismissible = false;
      markStageEvent(true);
      if (typeof keepEvent.__repaint === 'function') keepEvent.__repaint();
    }
  }

  // ---------------- 标题页 ----------------
  function titleScreen(hasSave) {
    return h('div', { class: 'vn-stage vn-stage--title' }, [
      bgLayer('title', ui.sceneEntry),
      h('div', { class: 'vn-title' }, [
        h('div', { class: 'vn-title__top' }, [
          h('div', { class: 'vn-title__crest' }, ['SCUSim']),
          h('div', { class: 'vn-title__foot' }, [
            h('label', { class: 'vn-link' }, [
              '导入存档',
              h('input', {
                type: 'file',
                accept: '.scusim,application/json',
                style: 'display:none;',
                onchange: (e) => {
                  const f = e && e.target && e.target.files && e.target.files[0];
                  if (f && callbacks.onImport) callbacks.onImport(f);
                },
              }),
            ]),
          ]),
        ]),
        h('h1', { class: 'vn-logo' }, [
          h('span', { class: 'vn-logo__line' }, [
            '我的',
            h('span', { class: 'vn-logo__line-big' }, [
              h('span', { class: 'vn-logo__hl vn-logo__hl--red' }, ['大学']),
              h('span', { class: 'vn-logo__gap' }, ['四年']),
            ]),
          ]),
          h('span', { class: 'vn-logo__line vn-logo__line--accent' }, [
            h('span', { class: 'vn-logo__tilt' }, ['果然']),
            h('span', { class: 'vn-logo__hl' }, ['有']),
            h('span', { class: 'vn-logo__small' }, ['or']),
            h('span', { class: 'vn-logo__hl vn-logo__big' }, ['没问题']),
            '！',
          ]),
        ]),
        h('p', { class: 'vn-logo__sub' }, ['在这里度过你的大学时光~']),
        h('div', { class: 'vn-title__mascots', 'aria-hidden': 'true' }, [
          h('img', { class: 'vn-mascot vn-mascot--girl', src: 'assets/mascot/girl.png', alt: '' }),
          h('img', { class: 'vn-mascot vn-mascot--boy', src: 'assets/mascot/boy.png', alt: '' }),
        ]),
        h('div', { class: 'vn-title__menu' }, [
          h('button', {
            class: 'vn-menu-btn vn-menu-btn--primary',
            onclick: () => startCreation(),
          }, [
            h('span', { class: 'vn-menu-btn__body' }, [
              h('span', { class: 'vn-menu-btn__label' }, ['开始新游戏']),
            h('span', { class: 'vn-menu-btn__hint' }, ['从大一开始']),
            ]),
          ]),
          h('button', {
            class: 'vn-menu-btn' + (hasSave ? '' : ' is-locked'),
            disabled: !hasSave,
            onclick: () => {
              if (hasSave && callbacks.onLoadGame) callbacks.onLoadGame();
            },
          }, [
            h('span', { class: 'vn-menu-btn__body' }, [
              h('span', { class: 'vn-menu-btn__label' }, ['继续游戏']),
            h('span', { class: 'vn-menu-btn__hint' }, [hasSave ? '读取存档' : '暂无存档']),
            ]),
          ]),
          h('button', {
            class: 'vn-menu-btn',
            onclick: () => {
              if (callbacks.onOpenGallery) callbacks.onOpenGallery();
            },
          }, [
            h('span', { class: 'vn-menu-btn__body' }, [
              h('span', { class: 'vn-menu-btn__label' }, ['图鉴']),
            h('span', { class: 'vn-menu-btn__hint' }, ['已达成的结局']),
            ]),
          ]),
          h('button', {
            class: 'vn-menu-btn',
            onclick: () => {
              if (callbacks.onOpenSettings) callbacks.onOpenSettings();
            },
          }, [
            h('span', { class: 'vn-menu-btn__body' }, [
              h('span', { class: 'vn-menu-btn__label' }, ['设置']),
            h('span', { class: 'vn-menu-btn__hint' }, ['动效 / 声音']),
            ]),
          ]),
        ]),
      ]),
    ]);
  }

  function renderTitle(hasSave) {
    closeAllOverlays();
    stopTypewriter();
    clearSeasonTheme();
    clearRoot();
    lastState = null;   // 回到标题页就没有「当前角色」，设置里不再提供换立绘
    ui.scene = 'title';
    titleSeq += 1;
    ui.sceneEntry = pickScene('title', titleSeq, 0);
    rootEl.appendChild(titleScreen(!!hasSave));
  }

  function mount(el, options) {
    rootEl = el;
    const opts = options || {};
    bindKeys();
    renderTitle(!!opts.hasSave);
  }

  /** 焦点在输入框 / 按钮上时，键盘交给浏览器原生处理（打字、按钮 Space/Enter 触发） */
  function isTypingOrInteractive(el) {
    let node = el;
    let guard = 0;
    while (node && node !== doc && guard < 20) {
      guard += 1;
      const tag = String(node.tagName || '').toLowerCase();
      if (tag === 'input' || tag === 'textarea' || tag === 'select' || tag === 'option') return true;
      if (tag === 'button' || tag === 'a' || tag === 'summary') return true;
      if (node.isContentEditable) return true;
      node = node.parentNode;
    }
    return false;
  }

  /**
   * 空格 / 回车 = 「点击对话框」：继续下一句台词、跳过打字机、关掉结算对白。
   * 直接派发 click，保证和鼠标点击走完全相同的逻辑（包括事件弹层里的逐句播放）。
   * @returns {boolean} 是否消费了这次按键
   */
  function pressAdvanceKey() {
    if (!rootEl) return false;
    // 面板叠在事件上时，空格/回车只服务面板，不推进背后的事件台词
    if (overlayEl && overlayEl !== eventEl) return false;
    const q = (sel) => (typeof rootEl.querySelector === 'function' ? rootEl.querySelector(sel) : null);

    // 1) 先推进对白：事件弹层的逐句台词 → 舞台上的结算/旁白对白
    const target =
      q('.vn-event .vn-dialogue__box--event')
      || q('.vn-event .vn-dialogue.is-clickable')
      || q('.vn-stage .vn-dialogue.is-clickable')
      || q('.vn-dialogue.is-clickable');
    if (target && typeof target.click === 'function') {
      target.click();
      return true;
    }

    // 2) 没有对白时，空格执行「本周行动 / 进入下一周」里第一个可用的那张卡。
    //    只在没有弹层时生效：事件弹层的选项是不可逆分支，必须显式点击或 Tab 后按空格。
    if (!overlayEl && typeof rootEl.querySelectorAll === 'function') {
      const list = Array.prototype.slice.call(rootEl.querySelectorAll('.vn-choices .vn-choice'));
      const choice = list.find((b) => !(b.classList && b.classList.contains('is-locked')));
      if (choice && typeof choice.click === 'function') {
        // 刚出现的一瞬间先吃掉按键，避免「连按空格」把上一段的第二下打进行动里
        if (Date.now() - choicesArmedAt < CHOICE_ARM_DELAY) return true;
        choice.click();
        return true;
      }
    }
    return false;
  }

  function bindKeys() {
    if (keysBound) return;
    if (!doc || typeof doc.addEventListener !== 'function') return;
    keysBound = true;
    doc.addEventListener('keydown', (e) => {
      if (!e || e.key == null) return;
      if (e.key === 'Escape') {
        closeAllPickers();
        if (overlayEl && overlayDismissible) closeOverlay();
        return;
      }
      if (e.defaultPrevented) return;
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      const key = e.key;
      const isSpace = key === ' ' || key === 'Spacebar' || key === 'Space';
      const isEnter = key === 'Enter';
      if (!isSpace && !isEnter) return;
      if (isTypingOrInteractive(e.target)) return;   // 输入框里打字、按钮上按空格：交给浏览器
      if (pressAdvanceKey()) e.preventDefault();
    });
    doc.addEventListener('click', () => closeAllPickers());
  }

  // ---------------- 创建角色 ----------------
  function makeCreationState() {
    const firstCollege = listOf('colleges')[0];
    return {
      step: 1,
      name: '',
      gender: '女',
      collegeId: firstCollege ? firstCollege.id : '',
      attributes: { knowledge: 5, social: 5, health: 5, money: 5 },
      tags: [],
      appearanceId: defaultAppearanceFor('女'),
    };
  }

  let creation = makeCreationState();

  function stepper(step) {
    const labels = ['名字', '性别', '学院', '属性', '标签', '立绘'];
    return h('div', { class: 'vn-stepper' }, labels.map((label, i) =>
      h('div', {
        class:
          'vn-step' +
          (i + 1 < step ? ' is-done' : '') +
          (i + 1 === step ? ' is-current' : ''),
      }, [h('i', {}, [String(i + 1)]), h('span', {}, [label])])
    ));
  }

  function creationPreview() {
    const app = findAppearance(creation.appearanceId);
    const art = spriteArtStyle(app);
    return h('aside', { class: 'vn-create__preview' }, [
      h('div', { class: 'vn-create__preview-stage' }, [
        h('div', { class: 'vn-preview-sprite' }, [
          art
            ? h('div', { class: 'vn-sprite__art', style: art })
            : h('div', { class: 'vn-sprite__frame vn-sprite__frame--preview' }, [
                h('span', {
                  class: 'vn-sprite__tint',
                  style: 'background:linear-gradient(180deg,' + app.c1 + ' 0%,' + app.c2 + ' 100%)',
                }),
                h('span', { class: 'vn-sprite__hint' }, ['立绘预览']),
                h('span', { class: 'vn-sprite__name' }, [app.name]),
              ]),
        ]),
      ]),
      h('div', { class: 'vn-create__summary' }, [
        h('div', { class: 'vn-create__name', id: 'vn-preview-name' }, [
          creation.name || '（还没有名字）',
        ]),
        h('div', { class: 'vn-create__meta' }, [
          creation.gender + ' · ' + findCollegeName(creation.collegeId),
        ]),
        h('div', { class: 'vn-create__attrs' }, (() => {
          const mods = selectedTagMods(creation.tags);
          return ATTRIBUTE_META.map((m) => {
            const base = Number(creation.attributes[m.key]) || 0;
            const d = Number(mods[m.key]) || 0;
            const eff = m.key === 'money' ? base + d : Math.max(0, base + d);
            return h('span', { class: 'vn-create__attr' }, [
              m.icon + ' ' + m.name + ' ' + eff,
              d
                ? h('i', { class: 'vn-create__attr-mod' + (d > 0 ? ' is-up' : ' is-down') }, [
                    (d > 0 ? '+' : '') + d,
                  ])
                : null,
            ]);
          });
        })()),
        h('div', { class: 'vn-create__tags' }, creation.tags.length
          ? creation.tags.map((t) => h('span', { class: 'pill pill--accent' }, [findTagName(t)]))
          : [h('span', { class: 'tiny muted' }, ['尚未选择标签'])]) ,
      ]),
    ]);
  }

  function creationNameStep() {
    const NAME_MAX = 12;
    const NAME_OK = /^[\u4e00-\u9fa5A-Za-z]+$/;
    const sanitize = (raw) => String(raw || '')
      .replace(/[^\u4e00-\u9fa5A-Za-z]/g, '')
      .slice(0, NAME_MAX);
    const input = h('input', {
      class: 'input input--vn',
      type: 'text',
      placeholder: '例如：林夕',
      value: creation.name,
      // 不用 maxlength：输入法在组合拼音时会被它卡住（就是「打几个字母打不进去」的元凶之一），
      // 长度改由 sanitize 里 slice(0, NAME_MAX) 兜底
      autocomplete: 'off',
      autocapitalize: 'off',
      spellcheck: 'false',
    });

    // 输入法（拼音/五笔）组合输入期间【绝不能改写 value】：
    // 原来每次 input 都回写一遍过滤结果，会在组合中途打断输入法，
    // 表现就是「打了几个字母之后突然打不进字了」。组合期间这里只记录、不动 DOM。
    let composing = false;
    const previewName = (raw) => {
      const node = doc.getElementById && doc.getElementById('vn-preview-name');
      if (node) node.textContent = String(raw || '') || '（还没有名字）';
    };
    function sync(raw, target) {
      const cleaned = sanitize(raw);
      if (target && target.value !== cleaned) target.value = cleaned;
      creation.name = cleaned;
      previewName(cleaned);
    }
    input.addEventListener('compositionstart', () => { composing = true; });
    input.addEventListener('compositionend', (e) => {
      composing = false;
      sync(e && e.target ? e.target.value : '', e && e.target);
    });
    input.addEventListener('input', (e) => {
      const raw = e && e.target ? e.target.value : '';
      // isComposing 在 Edge/Safari 上也可靠；两者任一为真都按「组合中」处理
      if (composing || (e && e.isComposing)) {
        creation.name = String(raw);
        previewName(raw);
        return;
      }
      sync(raw, e && e.target);
    });
    // 失焦兜底清理一次（组合被外部打断、或粘贴了非法字符）
    input.addEventListener('blur', (e) => {
      if (composing) return;
      sync(e && e.target ? e.target.value : '', e && e.target);
    });
    return h('div', { class: 'vn-form' }, [
      h('h2', { class: 'vn-form__title' }, ['你的名字']),
      h('div', { class: 'field' }, [input]),
      h('p', { class: 'vn-form__desc' }, ['只能使用汉字或英文字母，1–12 个字符（数字与符号不可用）。']),
      h('button', {
        class: 'btn btn--primary btn--block btn--lg',
        onclick: () => {
          // 输入法还开着（组合未确认）时先别提交，否则会把拼音当成名字
          if (composing) {
            if (input && typeof input.blur === 'function') input.blur();
            showError('请先按空格/回车确认输入法里的字');
            return;
          }
          const n = String(creation.name || '').trim();
          if (!n) {
            showError('请输入姓名');
            return;
          }
          if (!NAME_OK.test(n)) {
            showError('姓名只能包含汉字或英文字母');
            return;
          }
          if (n.length > NAME_MAX) {
            showError('姓名最多 ' + NAME_MAX + ' 个字符');
            return;
          }
          creation.name = n;
          creation.step = 2;
          renderCreation();
        },
      }, ['下一步 →']),
    ]);
  }

  function creationGenderStep() {
    const options = ['男', '女'];
    return h('div', { class: 'vn-form' }, [
      h('h2', { class: 'vn-form__title' }, ['性别']),
      h('p', { class: 'vn-form__desc' }, ['这将决定可选立绘的范围。']),
      h('div', { class: 'vn-opt-grid' }, options.map((g) =>
        h('button', {
          class: 'vn-opt vn-opt--plain' + (creation.gender === g ? ' is-selected' : ''),
          onclick: () => {
            creation.gender = g;
            creation.appearanceId = defaultAppearanceFor(g);
            renderCreation();
          },
        }, [
          h('span', { class: 'vn-opt__name' }, [g]),
        ])
      )),
      h('button', {
        class: 'btn btn--primary btn--block btn--lg',
        onclick: () => {
          creation.step = 3;
          renderCreation();
        },
      }, ['下一步 →']),
    ]);
  }

  /** 自绘下拉：原生 <select> 的悬停高亮由系统画，没法加圆角，所以自己做一个 */
  function picker(field) {
    const options = field.options || [];
    const current = options.find((o) => o.value === field.value) || options[0];
    const list = h(
      'div',
      { class: 'vn-picker__list', role: 'listbox' },
      options.map((o) =>
        h('button', {
          type: 'button',
          role: 'option',
          class: 'vn-picker__opt' + (current && o.value === current.value ? ' is-current' : ''),
          'aria-selected': current && o.value === current.value ? 'true' : 'false',
          onclick: (e) => {
            if (e && e.stopPropagation) e.stopPropagation();
            wrap.classList.remove('is-open');
            trigger.setAttribute('aria-expanded', 'false');
            if (field.onChange) field.onChange(o.value);
          },
        }, [o.label])
      )
    );
    const trigger = h('button', {
      type: 'button',
      class: 'vn-picker__field',
      'aria-haspopup': 'listbox',
      'aria-expanded': 'false',
      onclick: (e) => {
        if (e && e.stopPropagation) e.stopPropagation();
        const open = wrap.classList.contains('is-open');
        closeAllPickers();
        if (!open) {
          wrap.classList.add('is-open');
          trigger.setAttribute('aria-expanded', 'true');
          positionList(list, trigger);
        }
      },
    }, [
      h('span', { class: 'vn-picker__value' }, [current ? current.label : '请选择']),
      h('span', { class: 'vn-picker__caret', 'aria-hidden': 'true' }, ['▼']),
    ]);
    const wrap = h('div', { class: 'vn-picker' }, [trigger, list]);
    return wrap;
  }

  /**
   * 浮层定位：面板带 backdrop-filter，fixed 的包含块会变成面板而不是视口，
   * 所以先用 left/top=0 探一次原点，再按差值摆放。
   */
  function positionList(list, trigger) {
    if (!trigger || typeof trigger.getBoundingClientRect !== 'function') return;
    const view = (doc && doc.defaultView) || null;
    const vh = (view && view.innerHeight) || 800;
    const r = trigger.getBoundingClientRect();
    list.style.position = 'fixed';
    list.style.width = r.width + 'px';
    list.style.left = '0px';
    list.style.top = '0px';
    const origin = list.getBoundingClientRect();
    list.style.left = Math.round(r.left - origin.left) + 'px';
    list.style.top = Math.round(r.bottom + 8 - origin.top) + 'px';
    const room = vh - r.bottom - 24;
    list.style.maxHeight = Math.max(160, Math.min(280, room)) + 'px';
  }

  function closeAllPickers() {
    if (!rootEl || typeof rootEl.querySelectorAll !== 'function') return;
    try {
      const open = rootEl.querySelectorAll('.vn-picker.is-open');
      for (const el of open) {
        el.classList.remove('is-open');
        const t = el.querySelector('.vn-picker__field');
        if (t && t.setAttribute) t.setAttribute('aria-expanded', 'false');
      }
    } catch (_) {}
  }

  function creationCollegeStep() {
    const colleges = listOf('colleges');
    const select = picker({
      value: creation.collegeId,
      options: colleges.map((c) => ({ value: c.id, label: c.name })),
      onChange: (v) => {
        creation.collegeId = v;
        renderCreation();
      },
    });
    const cur = findCollege(creation.collegeId);
    return h('div', { class: 'vn-form' }, [
      h('h2', { class: 'vn-form__title' }, ['学院']),
      h('p', { class: 'vn-form__desc' }, ['每个学院的气质不太一样。']),
      h('div', { class: 'field' }, [select]),
      cur ? h('div', { class: 'vn-form__note' }, ['「' + cur.name + '」— ' + (cur.desc || '')]) : null,
      h('button', {
        class: 'btn btn--primary btn--block btn--lg',
        onclick: () => {
          if (!creation.collegeId) {
            showError('请选择学院');
            return;
          }
          creation.step = 4;
          renderCreation();
        },
      }, ['下一步 →']),
    ]);
  }

  function creationAttributeStep() {
    const used = ATTRIBUTE_META.reduce(
      (s, m) => s + (Number(creation.attributes[m.key]) || 0),
      0
    );
    const remain = TOTAL_POINTS - used;
    const rows = ATTRIBUTE_META.map((m) => {
      const val = Number(creation.attributes[m.key]) || 0;
      const minus = h('button', {
        class: 'vn-step-btn',
        'data-kind': 'minus',
        'aria-label': '减一',
        onclick: () => {
          if (val > 0) {
            creation.attributes[m.key] = val - 1;
            renderCreation();
          }
        },
      }, ['-']);
      const plus = h('button', {
        class: 'vn-step-btn',
        'data-kind': 'plus',
        'aria-label': '加一',
        onclick: () => {
          if (remain > 0) {
            creation.attributes[m.key] = val + 1;
            renderCreation();
          }
        },
      }, ['+']);
      return h('div', { class: 'vn-attr-row' }, [
        h('span', { class: 'vn-attr-name' }, [m.icon + ' ' + m.name]),
        h('div', { class: 'vn-attr-ctrl' }, [minus, h('b', {}, [String(val)]), plus]),
      ]);
    });
    return h('div', { class: 'vn-form' }, [
      h('h2', { class: 'vn-form__title' }, ['属性']),
      h('p', { class: 'vn-form__desc' }, ['原来初入大学的你是这样的。']),
      h('div', { class: 'vn-attr-list' }, rows),
      h('div', { class: 'vn-counter' + (remain === 0 ? ' is-ok' : '') }, [
        '剩余 ' + remain + ' 点',
      ]),
      h('button', {
        class: 'btn btn--primary btn--block btn--lg' + (remain === 0 ? '' : ' is-disabled'),
        disabled: remain !== 0,
        onclick: () => {
          if (remain === 0) {
            creation.step = 5;
            renderCreation();
          }
        },
      }, ['下一步 →']),
    ]);
  }

  function creationTagStep() {
    const tags = listOf('tags');
    const selected = creation.tags;
    return h('div', { class: 'vn-form' }, [
      h('h2', { class: 'vn-form__title' }, ['标签']),
      h('p', { class: 'vn-form__desc' }, ['定义你的大学四年。']),
      h('div', { class: 'vn-tag-grid' }, tags.map((t) => {
        const sel = selected.indexOf(t.id) >= 0;
        return h('button', {
          class: 'vn-tag' + (sel ? ' is-selected' : ''),
          onclick: () => {
            if (sel) {
              creation.tags = creation.tags.filter((x) => x !== t.id);
            } else if (creation.tags.length < REQUIRED_TAGS) {
              creation.tags.push(t.id);
            } else {
              showError('最多选择 ' + REQUIRED_TAGS + ' 个标签');
              return;
            }
            renderCreation();
          },
        }, [
          h('b', {}, [t.name || t.id]),
          h('small', {}, [t.desc || '']),
          h('span', { class: 'vn-tag__mods' }, tagMods(t).map((d) =>
            h('span', { class: 'vn-tag__mod' + (d.delta > 0 ? ' is-up' : ' is-down') }, [
              d.name + (d.delta > 0 ? '+' : '') + d.delta,
            ])
          )),
        ]);
      })),
      h('div', { class: 'vn-counter' + (selected.length === REQUIRED_TAGS ? ' is-ok' : '') }, [
        '已选 ' + selected.length + ' / ' + REQUIRED_TAGS + (selected.length === REQUIRED_TAGS ? ' · 可以继续' : ''),
      ]),
      h('p', { class: 'vn-tag-sum' }, [
        selected.length
          ? '属性合计：' + (tagModsText(selectedTagMods(selected)) || '无')
          : '标签会直接改变开局属性（加成与代价同时生效）',
      ]),
      h('button', {
        class:
          'btn btn--primary btn--block btn--lg' +
          (selected.length === REQUIRED_TAGS ? '' : ' is-disabled'),
        disabled: selected.length !== REQUIRED_TAGS,
        onclick: () => {
          if (selected.length !== REQUIRED_TAGS) {
            showError('请选择 ' + REQUIRED_TAGS + ' 个标签');
            return;
          }
          creation.step = 6;
          renderCreation();
        },
      }, ['下一步 →']),
    ]);
  }

  function creationAppearanceStep() {
    // 只列出与已选性别匹配的立绘（没有匹配项时才回退到全部）
    const matched = APPEARANCES.filter((a) => a.gender === creation.gender);
    const list = matched.length ? matched : APPEARANCES;
    if (!list.some((a) => a.id === creation.appearanceId)) {
      creation.appearanceId = list[0].id;
    }
    return h('div', { class: 'vn-form' }, [
      h('h2', { class: 'vn-form__title' }, ['立绘']),
      h('p', { class: 'vn-form__desc' }, ['选一个你喜欢的形象。']),
      h('div', { class: 'vn-opt-grid' }, list.map((app) => {
        const sel = creation.appearanceId === app.id;
        const art = spriteArtStyle(app);
        return h('button', {
          class: 'vn-opt' + (sel ? ' is-selected' : ''),
          onclick: () => {
            creation.appearanceId = app.id;
            renderCreation();
          },
        }, [
          h('span', { class: 'vn-opt__art' }, [
            art
              ? h('span', { class: 'vn-opt__art-img', style: art })
              : h('span', {
                  class: 'vn-opt__art-tone',
                  style: 'background:linear-gradient(160deg,' + app.c1 + ',' + app.c2 + ')',
                }),
          ]),
          h('span', { class: 'vn-opt__name' }, [app.name]),
          h('span', { class: 'vn-opt__flag' }, [app.gender + ' · ' + (sel ? '已选择' : '点击选择')]),
        ]);
      })),
      h('button', {
        class: 'btn btn--primary btn--block btn--lg',
        onclick: () => submitCreation(),
      }, ['开始大学生活 →']),
    ]);
  }

  function creationFooter() {
    return h('div', { class: 'vn-create__foot' }, [
      creation.step > 1
        ? h('button', {
            class: 'btn btn--ghost',
            onclick: () => {
              creation.step -= 1;
              renderCreation();
            },
          }, ['← 上一步'])
        : h('button', {
            class: 'btn btn--ghost',
            onclick: () => {
              if (callbacks.onOpenMenu) callbacks.onOpenMenu();
            },
          }, ['返回主页']),
      h('span', { class: 'tiny muted' }, ['第 ' + creation.step + ' / 6 步']),
    ]);
  }

  function submitCreation() {
    const opts = {
      name: creation.name,
      gender: creation.gender,
      collegeId: creation.collegeId,
      attributes: {
        knowledge: Number(creation.attributes.knowledge) || 0,
        social: Number(creation.attributes.social) || 0,
        health: Number(creation.attributes.health) || 0,
        money: Number(creation.attributes.money) || 0,
      },
      tags: creation.tags.slice(0, REQUIRED_TAGS),
      appearance: creation.appearanceId,
    };
    if (callbacks.onNewGame) callbacks.onNewGame(opts);
  }

  function renderCreation() {
    closeAllOverlays();
    stopTypewriter();
    clearRoot();
    ui.appearanceId = creation.appearanceId;
    let body;
    switch (creation.step) {
      case 1: body = creationNameStep(); break;
      case 2: body = creationGenderStep(); break;
      case 3: body = creationCollegeStep(); break;
      case 4: body = creationAttributeStep(); break;
      case 5: body = creationTagStep(); break;
      default: body = creationAppearanceStep(); break;
    }
    rootEl.appendChild(
      h('div', { class: 'vn-stage vn-stage--creation' }, [
        bgLayer('create', BG.createWelcome),
        h('div', { class: 'vn-create' }, [
          creationPreview(),
          h('section', { class: 'vn-create__panel' }, [
            h('div', { class: 'vn-create__head' }, [
              h('h1', { class: 'vn-create__title' }, ['录入信息']),
              stepper(creation.step),
            ]),
            h('div', { class: 'vn-create__body' }, [body]),
            creationFooter(),
          ]),
        ]),
      ])
    );
  }

  function startCreation() {
    clearSeasonTheme();
    creation = makeCreationState();
    renderCreation();
  }

  // ---------------- 弹层：菜单抽屉 ----------------
  function openMenu() {
    const items = [
      { label: '保存进度', hint: '写入存档', run: () => {
        if (callbacks.onOpenSaveSlots) callbacks.onOpenSaveSlots();
        else if (callbacks.onSave) callbacks.onSave();
      } },
      { label: '读取进度', hint: '选择存档读取', run: () => {
        if (callbacks.onOpenLoadSlots) callbacks.onOpenLoadSlots();
        else if (callbacks.onLoadGame) callbacks.onLoadGame();
      } },
      { label: '剧情回放', hint: '重看本周的对话', run: () => showBacklog() },
      { label: '设置', hint: '立绘 / 动效 / 声音', run: () => { if (callbacks.onOpenSettings) callbacks.onOpenSettings(); } },
      { label: '商城', hint: '敬请期待', locked: true, run: () => showToast('商城还没开门呢', 'warning') },
    ];
    const scrim = h('div', {
      class: 'vn-scrim',
      onclick: (e) => {
        if (e.target === scrim) closeOverlay();
      },
    }, [
      h('aside', { class: 'vn-drawer' }, [
        h('div', { class: 'vn-drawer__head' }, [
          h('span', { class: 'vn-drawer__title' }, ['菜单']),
          h('button', { class: 'vn-icon vn-icon--close', onclick: () => closeOverlay() }, ['×']),
        ]),
        h('div', { class: 'vn-drawer__body' }, items.map((it) =>
          h('button', {
            class: 'vn-menu-btn' + (it.locked ? ' is-locked' : ''),
            onclick: () => {
              closeOverlay();
              it.run();
            },
          }, [
            h('span', { class: 'vn-menu-btn__label' }, [it.label]),
            h('span', { class: 'vn-menu-btn__hint' }, [it.hint]),
          ])
        )),
        h('div', { class: 'vn-drawer__foot' }, [
          h('button', {
            class: 'vn-link',
            onclick: () => {
              closeOverlay();
              if (callbacks.onOpenMenu) callbacks.onOpenMenu();
            },
          }, ['返回主页']),
          h('button', {
            class: 'vn-link',
            onclick: () => {
              closeOverlay();
              if (callbacks.onExport) callbacks.onExport();
            },
          }, ['导出存档']),
          h('button', {
            class: 'vn-link',
            onclick: () => {
              showConfirm({
                title: '清除存档',
                message: '是否确认清除全部存档？包括现在正在进行的游戏。图鉴中已达成的结局不会消失。',
                confirmLabel: '确认清除',
                onConfirm: () => {
                  if (callbacks.onClearSave) callbacks.onClearSave();
                },
              });
            },
          }, ['清除存档']),
        ]),
        h('div', { class: 'vn-drawer__credit' }, ['SCUSim · 模拟你的大学四年']),
      ]),
    ]);
    mountOverlay(scrim);
  }

  // ---------------- 弹层：事件（VN 台词逐段播放 + 选项） ----------------
  function showEvent(ev) {
    if (!ev || !rootEl) return;
    // 新事件顶掉旧事件与任何面板：事件层只能有一层
    closeAllOverlays();
    const def = findEventById(ev.eventId) || {};
    const title = def.name || ev.eventId || '事件';
    // 有 lines 就按台词段播放（旁白 / 角色台词交替），否则退回单段 text
    const rawLines = Array.isArray(def.lines) && def.lines.length
      ? def.lines
      : [{ speaker: title, text: def.text || '' }];
    const lines = rawLines.map((l) => ({
      speaker: (l && l.speaker) || '',
      text: (l && l.text) || '',
      emotion: (l && l.emotion) || 'neutral',
    }));
    const options = Array.isArray(ev.options) && ev.options.length
      ? ev.options
      : (Array.isArray(def.options) ? def.options : []);
    // 前置不足时的说明条（默认隐藏，由 showHint 填入）
    const hintEl = h('p', { class: 'vn-event__hint' }, ['']);
    const npcWrap = h('div', { class: 'vn-event__npc' }, []);
    const textEl = h('p', { class: 'vn-text' });
    const speakerEl = h('div', { class: 'vn-speaker' });
    const nextEl = h('div', { class: 'vn-next is-on', title: '点击或按空格继续' }, ['▼ 点击 / 空格 继续']);

    const choiceWrap = h('div', {
      class: 'vn-choices vn-choices--event'
        + (def.layout === 'grid' ? ' is-grid' : '')
        + (options.length >= 4 ? ' is-many' : '')
        + (lines.length > 1 ? ' is-waiting' : ''),
    }, options.map((o) => {
      const hints = Array.isArray(o.hints) ? o.hints : [];
      const meta = hints.map((x) => x.text || ('↑ ' + (x.name || x.charId) + ' 好感+' + x.delta)).join(' · ');
      const locked = o.enabled === false;
      return choiceButton({
        label: o.label || o.id,
        meta: locked ? (o.reason || '暂时没法选') : meta,
        locked,
        title: locked ? (o.reason || '') : '',
        // 选项绑定了角色（迎新晚会选人）：悬停即预览对方立绘
        onEnter: o.charId && !locked ? () => previewNpc(o.charId) : null,
        onClick: () => {
          if (callbacks.onResolveEvent) callbacks.onResolveEvent(o.id);
        },
      });
    }));

    const EMOTIONS = ['neutral', 'smile', 'sad', 'shy', 'surprise'];
    function setEmotion(emo) {
      const npcEl = npcWrap.firstChild;
      if (!npcEl || !npcEl.classList) return;
      for (const e of EMOTIONS) npcEl.classList.remove('vn-npc--' + e);
      npcEl.classList.add('vn-npc--' + (emo || 'neutral'));
    }

    /** 悬停某个「选人」选项时，右侧立刻换成那个人的立绘。 */
    function previewNpc(charId) {
      const layer = npcLayer(charId, 'neutral');
      if (!layer) return;
      while (npcWrap.children && npcWrap.children.length) {
        npcWrap.removeChild(npcWrap.children[0]);
      }
      npcWrap.appendChild(layer);
    }

    let idx = 0;
    function paint(i) {
      const line = lines[Math.max(0, Math.min(lines.length - 1, i))];
      speakerEl.textContent = line.speaker || '';
      speakerEl.style.display = line.speaker ? '' : 'none';
      typeText(textEl, line.text);
      if (def.charId) setEmotion(line.emotion);
    }
    function revealChoices() {
      choiceWrap.classList.remove('is-waiting');
      nextEl.classList.remove('is-on');
    }
    function advance() {
      if (idx < lines.length - 1) {
        idx += 1;
        paint(idx);
        return;
      }
      revealChoices();
    }

    if (def.charId) {
      const layer = npcLayer(def.charId, lines[0].emotion);
      if (layer) npcWrap.appendChild(layer);
    }

    const node = h('div', { class: 'vn-event' }, [
      h('div', { class: 'vn-event__scrim' }),
      npcWrap,
      h('div', { class: 'vn-event__inner' }, [
        h('div', { class: 'vn-event__tag' }, ['◆ ' + title]),
        choiceWrap,
        hintEl,
        h('div', { class: 'vn-dialogue' }, [
          h('div', { class: 'vn-dialogue__box vn-dialogue__box--event', onclick: advance }, [
            speakerEl,
            textEl,
            nextEl,
          ]),
        ]),
      ]),
    ]);
    eventHintEl = hintEl;
    // 事件层：记住 eventId 与「重绘后补画当前这段台词」的钩子。
    // 选到一半打开存档/关系/回放/菜单时，事件层不拆，面板叠在上面。
    node.__eventId = ev.eventId;
    node.__repaint = () => paint(idx);
    mountOverlay(node, null, false, { event: true });
    markStageEvent(true);
    paint(0);
    if (lines.length <= 1) revealChoices();
  }

  // ---------------- 弹层：结局 ----------------
  function showEnding(e) {
    if (!e || !rootEl) return;
    // 结局是终点：事件层与面板一起收掉
    closeAllOverlays();
    const state = lastState || {};
    const attrs = (state.player && state.player.attributes) || {};
    const node = h('div', { class: 'vn-ending' }, [
      h('div', { class: 'vn-ending__card' }, [
        h('div', { class: 'vn-ending__rank' }, ['🎓 毕业结局']),
        h('h2', { class: 'vn-ending__name' }, [e.name || '结局']),
        h('p', { class: 'vn-ending__desc' }, [e.desc || '']),
        h('div', { class: 'vn-ending__stats' }, ATTRIBUTE_META.map((m) =>
          h('span', { class: 'vn-ending__stat' }, [
            m.icon + ' ' + m.name + ' ' + (Number(attrs[m.key]) || 0),
          ])
        )),
        h('div', { class: 'vn-ending__actions' }, [
          h('button', {
            class: 'btn btn--primary btn--block btn--lg',
            onclick: () => {
              closeOverlay();
              if (callbacks.onOpenMenu) callbacks.onOpenMenu();
            },
          }, ['返回主页']),
          h('button', {
            class: 'btn btn--secondary btn--block',
            onclick: () => {
              closeOverlay();
              startCreation();
            },
          }, ['再玩一次']),
        ]),
      ]),
    ]);
    mountOverlay(node, null, false);
  }

  // ---------------- 弹层：学期结算 / 期末成绩（由协调层弹窗队列调用） ----------------
  function showExam(settlement, done) {
    if (!rootEl) return;
    closePanel();
    const s = settlement || {};
    const subjects = Array.isArray(s.subjects) ? s.subjects : [];
    const finish = () => {
      closeOverlay();
      if (typeof done === 'function') done();
    };
    const infoCell = (k, v) => h('div', { class: 'vn-profile__cell' }, [
      h('div', { class: 'vn-profile__k' }, [k]),
      h('div', { class: 'vn-profile__v' }, [String(v)]),
    ]);

    const rows = subjects.map((sub) => {
      const score = Number(sub && sub.score);
      const gpa = Number(sub && sub.gpa);
      return h('div', { class: 'vn-score__row' }, [
        h('span', { class: 'vn-score__sem' }, [(sub && sub.name) || '科目']),
        h('span', { class: 'vn-score__val' }, [Number.isFinite(score) ? score + ' 分' : '—']),
        Number.isFinite(gpa) ? h('span', { class: 'vn-score__gpa' }, ['绩点 ' + gpa.toFixed(2)]) : null,
        sub && sub.passed === false ? h('span', { class: 'vn-score__fail' }, ['挂科']) : null,
      ]);
    });

    const body = [
      h('div', { class: 'vn-score' }, [
        h('div', { class: 'vn-score__head vn-score__head--static' }, [
          '第 ' + (s.semester || '?') + ' 学期 · 期末考试',
        ]),
        subjects.length
          ? h('div', { class: 'vn-score__list' }, rows)
          : h('p', { class: 'vn-score__empty' }, ['本次没有科目成绩。']),
      ]),
      h('div', { class: 'vn-profile__meta vn-profile__meta--4' }, [
        infoCell('学期绩点', Number.isFinite(Number(s.semesterGpa)) ? Number(s.semesterGpa).toFixed(2) : '—'),
        infoCell('总绩点', Number.isFinite(Number(s.totalGpa)) ? Number(s.totalGpa).toFixed(2) : '—'),
        infoCell('本学期挂科', (Number(s.failedThisSemester) || 0) + ' 门'),
        infoCell('累计挂科', (Number(s.failedCourses) || 0) + ' 门'),
      ]),
      s.warning
        ? h('div', { class: 'vn-exam__warn' }, ['已触发学业警示：累计挂科达到阈值'])
        : null,
    ];

    const node = h('div', { class: 'vn-modal-scrim' }, [
      h('div', { class: 'vn-modal vn-modal--wide', role: 'dialog', 'aria-modal': 'true' }, [
        h('div', { class: 'vn-modal__head' }, [
          h('h3', { class: 'vn-modal__title' }, ['学期结算']),
        ]),
        h('div', { class: 'vn-modal__body' }, body),
        h('div', { class: 'vn-modal__foot' }, [
          h('button', { class: 'btn btn--primary btn--block btn--lg', onclick: finish }, ['继续']),
        ]),
      ]),
    ]);
    mountOverlay(node, null, false);
  }
  function modalShell(title, bodyChildren, footChildren, wide) {
    return h('div', {
      class: 'vn-modal-scrim',
      onclick: (ev) => {
        const self = ev && ev.target;
        if (self && self.className && String(self.className).indexOf('vn-modal-scrim') === 0) {
          closeOverlay();
        }
      },
    }, [
      h('div', {
        class:
          'vn-modal' +
          (wide === 'xl' ? ' vn-modal--xl' : wide ? ' vn-modal--wide' : ''),
      }, [
        h('div', { class: 'vn-modal__head' }, [
          h('h3', { class: 'vn-modal__title' }, [title]),
          h('button', { class: 'vn-icon vn-icon--close', onclick: () => closeOverlay() }, ['×']),
        ]),
        h('div', { class: 'vn-modal__body' }, bodyChildren),
        footChildren ? h('div', { class: 'vn-modal__foot' }, footChildren) : null,
      ]),
    ]);
  }

  function showGallery(g) {
    if (!rootEl) return;
    closePanel();
    const unlocked = g && Array.isArray(g.unlocked) ? g.unlocked : [];
    const list = listOf('endings');
    const items = list.map((e) => {
      const got = unlocked.indexOf(e.id) >= 0;
      return h('div', { class: 'vn-gallery__item' + (got ? '' : ' is-locked') }, [
        h('div', { class: 'vn-gallery__row' }, [
          h('b', { class: 'vn-gallery__name' }, [got ? (e.name || e.id) : '？？？']),
          h('span', { class: 'vn-gallery__flag' }, [got ? '已达成' : '未达成']),
        ]),
        h('p', { class: 'vn-gallery__desc' }, [
          got ? (e.desc || '') : '继续游玩以达成。',
        ]),
      ]);
    });
    const body = [
      h('p', { class: 'vn-modal__lead' }, [
        '已达成 ' + unlocked.length + ' / ' + list.length + ' 个结局',
      ]),
      h('div', { class: 'vn-gallery' }, items),
    ];
    mountOverlay(
      modalShell('结局图鉴', body, [
        h('button', { class: 'btn btn--secondary btn--block', onclick: () => closeOverlay() }, ['关闭']),
      ], true)
    );
  }

  // ---------------- 校区（望江 / 江安） ----------------
  let mapCampus = null;   // 当前展示的校区（没选地点时用来切图）

  function campusesOf() {
    const conf = (config && config.locations) || {};
    return Array.isArray(conf.campuses) ? conf.campuses : [];
  }

  /** 当前应该展示哪个校区：优先「人所在的校区」，其次手动切换过的，最后默认 */
  /**
   * 当前看的是哪个校区的地图：
   *  - preferTab=true（在弹窗里点了「江安/望江」页签）→ 以页签为准，
   *    这样站在江安也能翻到望江的地图；否则以所在地点的校区为准。
   */
  function activeCampus(state, preferTab) {
    const list = campusesOf();
    if (!list.length) return null;
    if (preferTab && mapCampus) {
      const hit = list.find((c) => c.id === mapCampus);
      if (hit) return hit;
    }
    const loc = locationOf(state);
    if (loc && loc.campus) {
      const hit = list.find((c) => c.id === loc.campus);
      if (hit) return hit;
    }
    if (mapCampus) {
      const hit = list.find((c) => c.id === mapCampus);
      if (hit) return hit;
    }
    const conf = (config && config.locations) || {};
    const def = conf.defaultCampus || (list[0] && list[0].id);
    return list.find((c) => c.id === def) || list[0];
  }

  function campusTabs(state, preferTab) {
    const list = campusesOf();
    if (list.length < 2) return null;
    const cur = activeCampus(state, preferTab);
    return h('div', { class: 'vn-map__tabs' }, list.map((c) =>
      h('button', {
        type: 'button',
        class: 'vn-map__tab' + (cur && cur.id === c.id ? ' is-on' : ''),
        title: '切换到' + c.name + '校区的地图',
        onclick: () => {
          mapCampus = c.id;
          // 弹窗里点页签：按页签强制切换地图（否则会一直被「所在校区」盖回去）
          if (overlayEl) showMap(true);
          else if (lastState) render(lastState, {});
        },
      }, [c.name])
    ));
  }

  /** 地图上的一枚图钉 */
  function mapPin(l, state) {
    const st = state || lastState || {};
    const health = Number(st.player && st.player.attributes && st.player.attributes.health) || 0;
    const need = Number(l.requiresHealth) || 0;
    const locked = health < need;
    // 行动点用完 = 这一周的行动周期结束：这时候不让再换地点（避免把自动推进顶掉）
    const ap = Number(st.actionPoints);
    const noAp = Number.isFinite(ap) && ap <= 0;
    const here = (st.player && st.player.location) === l.id;
    return h('button', {
      class: 'vn-map__pin' + (here ? ' is-here' : '') + (locked || noAp ? ' is-locked' : ''),
      type: 'button',
      style: 'left:' + (Number(l.x) || 50) + '%;top:' + (Number(l.y) || 50) + '%',
      title: locked ? '需要健康 ' + need
        : noAp ? '行动点用完了，这周不能再换地点'
        : (l.desc || l.name),
      onclick: () => {
        if (locked) {
          showToast('健康 ' + health + ' 点，进「' + l.name + '」需要 ' + need + ' 点', 'warning');
          return;
        }
        if (noAp) {
          showToast('行动点用完了，这周不能再换地点', 'warning');
          return;
        }
        if (l.campus) mapCampus = l.campus;   // 记住这次去的是哪个校区
        if (callbacks.onMoveLocation) callbacks.onMoveLocation(l.id);
      },
    }, [
      h('i', { class: 'vn-map__dot' }),
      h('span', {
        class: 'vn-map__tag',
        // 只挪文字胶囊，图钉尖仍钉在锚点上，避免盖住地图自带的黑字标注
        style: 'transform:translate(' + (Number(l.labelDx) || 0) + 'px,'
          + (Number(l.labelDy) || 0) + 'px)',
      }, [
        h('span', { class: 'vn-map__name' }, [l.name]),
        locked
          ? h('span', { class: 'vn-map__need' }, ['健康 ' + need])
          : noAp
          ? h('span', { class: 'vn-map__need' }, ['行动点用完'])
          : null,
      ]),
    ]);
  }

  /** 地图舞台：还没选地点时的整屏地图（图片按比例铺满，图钉跟着画布走） */
  function mapStage(state) {
    const campus = activeCampus(state);
    const list = listOf('locations').filter((l) =>
      !campus || !l.campus || l.campus === campus.id);
    const mapArt = (campus && campus.mapArt) || '';
    const aspect = (campus && campus.aspect) || '2560 / 1440';
    return h('div', { class: 'vn-map-stage' }, [
      h('div', {
        class: 'vn-map-stage__canvas',
        style: 'aspect-ratio:' + aspect
          + (mapArt ? ';background-image:url("assets/map/' + mapArt + '")' : ''),
      }, [
        h('div', { class: 'vn-map-stage__pins' }, list.map((l) => mapPin(l, state))),
      ]),
      h('div', { class: 'vn-map-stage__hint' }, ['选择今天要去的地方']),
      campusTabs(state),
    ]);
  }

  // ---------------- 弹层：校园地图（选择地点） ----------------
  function showMap(preferTab) {
    if (!rootEl) return;
    const list = listOf('locations');
    if (!list.length) {
      showToast('还没有配置地点', 'warning');
      return;
    }
    closePanel();   // 页签切换会重开弹窗，先关掉旧的面板，事件层保留
    const st = lastState || {};
    const campus = activeCampus(st, preferTab);
    const hereList = list.filter((l) => !campus || !l.campus || l.campus === campus.id);
    const mapArt = (campus && campus.mapArt) || '';
    const aspect = (campus && campus.aspect) || '2560 / 1440';
    const apNow = Number(st.actionPoints) || 0;
    const apMax = balanceOf('actionPointsPerTurn', 4);
    const locNow = locationOf(st);
    const canMove = apNow > 0;

    const body = [
      campusTabs(st, preferTab),
      h('p', { class: 'vn-modal__lead' }, [
        canMove
          ? '行动点 ' + apNow + ' / ' + apMax + ' · 换地点不消耗行动点'
            + '（当前：' + (locNow ? locNow.name : '地图上') + ' · 地图：' + (campus ? campus.name : '校园') + '）'
          : '这周的行动点用完了，下周再换地点',
      ]),
      h('div', {
        class: 'vn-map',
        style: 'aspect-ratio:' + aspect,
      }, [
        mapArt
          ? h('div', {
              class: 'vn-map__art',
              style: 'background-image:url("assets/map/' + mapArt + '")',
            })
          : null,
      ].concat(hereList.map((l) => mapPin(l, st)))),
    ];
    mountOverlay(
      modalShell('选择地点', body, [
        h('button', { class: 'btn btn--secondary btn--block', onclick: () => closeOverlay() }, ['取消']),
      ], 'xl')
    );
  }

  // ---------------- 弹层：存档位（保存 / 读取） ----------------
  function formatSavedAt(ms) {
    const t = Number(ms);
    if (!Number.isFinite(t) || t <= 0) return '';
    const d = new Date(t);
    if (Number.isNaN(d.getTime())) return '';
    const pad = (n) => (n < 10 ? '0' + n : String(n));
    return (d.getMonth() + 1) + '/' + d.getDate() + ' ' + pad(d.getHours()) + ':' + pad(d.getMinutes());
  }

  function showSlots(mode, slots) {
    if (!rootEl) return;
    closePanel();
    const isLoad = mode === 'load';
    const list = Array.isArray(slots) ? slots : [];
    // 存档位固定展示：自动存档 1 个 + 手动位 1~6（空位也要占位显示）
    const bySlot = new Map();
    for (const s of list) {
      if (s && typeof s.slot === 'number') bySlot.set(s.slot, s);
    }
    const auto = bySlot.get(0) || null;
    const manual = [];
    for (let i = 1; i <= 6; i += 1) manual.push(bySlot.get(i) || { slot: i });

    const card = (s, slotNo, isAuto) => {
      const empty = !s || !(Number(s.turn) > 0);
      const label = isAuto ? '自动存档' : '存档 ' + slotNo;
      const openLoad = () => {
        if (empty) {
          showToast(isAuto ? '还没有自动存档' : '这个存档位是空的', 'warning');
          return;
        }
        if (callbacks.onLoadSlot) callbacks.onLoadSlot(s.slot);
        else if (callbacks.onLoadGame) callbacks.onLoadGame();
      };
      const saveHere = () => {
        const doSave = () => {
          if (callbacks.onSaveSlot) callbacks.onSaveSlot(s.slot);
          else if (callbacks.onSave) callbacks.onSave();
        };
        // 手动存档位已有内容 → 先确认；自动存档始终直接覆盖
        if (!empty && !isAuto) {
          showConfirm({
            title: '保存进度',
            message: '是否覆盖当前存档？',
            confirmLabel: '覆盖',
            onConfirm: doSave,
          });
          return;
        }
        doSave();
      };
      return h('div', {
        class: 'vn-slot' + (empty ? ' is-empty' : '')
          + (isAuto ? ' vn-slot--auto' : '')
          + (isLoad ? ' is-load' : ' is-save'),
      }, [
        h('button', {
          class: 'vn-slot__main',
          type: 'button',
          onclick: isLoad ? openLoad : saveHere,
        }, [
          h('span', { class: 'vn-slot__no' }, [label]),
          empty
            ? h('span', { class: 'vn-slot__empty' }, ['空存档'])
            : h('span', { class: 'vn-slot__name' }, [s.name || '无名']),
          empty
            ? null
            : h('span', { class: 'vn-slot__meta' }, [
                semesterLabel(s.turn) + ' · 第 ' + (s.turn || 0) + ' 周 · 金钱 ' + (s.money || 0),
              ]),
          empty || !s.savedAt ? null : h('span', { class: 'vn-slot__time' }, [formatSavedAt(s.savedAt)]),
        ]),
        !empty && !isAuto && callbacks.onDeleteSlot
          ? h('button', {
              class: 'vn-slot__del',
              type: 'button',
              onclick: (e) => {
                if (e && typeof e.stopPropagation === 'function') e.stopPropagation();
                callbacks.onDeleteSlot(s.slot);
              },
            }, ['删除'])
          : null,
      ]);
    };

    const body = [
      auto ? h('div', { class: 'vn-slot-grid vn-slot-grid--auto' }, [card(auto, 0, true)]) : null,
      h('div', { class: 'vn-slot-grid' }, manual.map((s, i) => card(s, s.slot || i + 1, false))),
    ];
    mountOverlay(
      modalShell(isLoad ? '读取进度' : '保存进度', body, [
        h('button', { class: 'btn btn--secondary btn--block', onclick: () => closeOverlay() }, ['取消']),
      ], true)
    );
  }

  // ---------------- 弹层：关系（人物卡 + 好感 + 剧情片段） ----------------
  function showRelations() {
    if (!rootEl) return;
    closePanel();
    const state = lastState || {};
    const rels = (state.player && state.player.relations) || {};
    const seen = Array.isArray(state.eventHistory) ? state.eventHistory : [];
    const chars = charactersList();
    const max = balanceOf('affinityMax', 100);
    const rows = chars.map((c) => {
      const rel = rels[c.id] || { affinity: 0, met: false };
      const stages = Array.isArray(c.stages) ? c.stages : [];
      const stage = stages.filter((s) => Number(s.at) <= Number(rel.affinity)).pop()
        || stages[0] || { name: '陌生' };
      const total = eventsOfCharacter(c.id);
      const got = allEvents().filter((e) => e && e.charId === c.id && seen.indexOf(e.id) >= 0).length;
      const file = (c.portrait && c.portrait.file) || '';
      const silhouette = !file || (c.portrait && c.portrait.silhouette);
      const cutout = !silhouette && !!(c.portrait && c.portrait.cutout);
      const pct = Math.max(0, Math.min(100, (Number(rel.affinity) || 0) / max * 100));
      return h('div', { class: 'vn-rel' + (rel.met ? '' : ' is-unmet') }, [
        h('div', { class: 'vn-rel__card' }, [
          h('div', {
            class: 'vn-rel__art' + (silhouette ? ' is-silhouette' : '') + (cutout ? ' is-cutout' : ''),
            style: silhouette ? '' : 'background-image:url("' + file + '")',
          }, silhouette
            ? [h('span', { class: 'vn-rel__initial' }, [String(c.name || '?').slice(0, 1)])]
            : []),
          h('div', { class: 'vn-rel__body' }, [
            h('div', { class: 'vn-rel__row' }, [
              h('b', { class: 'vn-rel__name' }, [rel.met ? c.name : '？？？']),
              h('span', { class: 'vn-rel__stage' }, [rel.met ? stage.name : '未遇见']),
            ]),
            // 称号：config 里写好但此前从未渲染；未遇见时不剧透
            rel.met && c.title ? h('div', { class: 'vn-rel__title' }, [c.title]) : null,
            h('p', { class: 'vn-rel__role' }, [rel.met ? (c.role || '') : '还没在校园里遇见。']),
            // 人物简介：同上，已遇见才显示
            rel.met && c.intro ? h('p', { class: 'vn-rel__intro' }, [c.intro]) : null,
            h('div', { class: 'vn-rel__bar' }, [
              h('i', { style: 'width:' + pct + '%' }),
            ]),
            h('div', { class: 'vn-rel__meta' }, [
              '好感 ' + (rel.met ? (Number(rel.affinity) || 0) : 0) + ' / ' + max
                + (total ? ' · 片段 ' + got + '/' + total : ''),
            ]),
          ]),
        ]),
      ]);
    });
    const body = [
      h('p', { class: 'vn-modal__lead' }, [
        '朋友有很多，恋爱对象只有一个哦。',
      ]),
      chars.length
        ? h('div', { class: 'vn-rel-grid' }, rows)
        : h('p', { class: 'tiny muted' }, ['这一局没有可攻略的角色。']),
    ];
    mountOverlay(modalShell('关系', body, [
      h('button', { class: 'btn btn--secondary btn--block', onclick: () => closeOverlay() }, ['关闭']),
    ], 'xl'));
  }

  // ---------------- 弹层：角色信息（点 HUD 姓名牌打开） ----------------
  function showProfile() {
    if (!rootEl || !lastState) return;
    closePanel();
    const state = lastState;
    const player = state.player || {};
    const attrs = player.attributes || {};
    const maxTurn = balanceOf('turns', 40);
    const apMax = balanceOf('actionPointsPerTurn', 4);
    const academics = state.academics || {};
    // 兼容两种学业结构：旧存档只有 semesterScores，新引擎还会写 semesterRecords[].subjects
    const records = Array.isArray(academics.semesterRecords) ? academics.semesterRecords : [];
    const subjectScores = [];
    for (const rec of records) {
      if (!rec) continue;
      if (Array.isArray(rec.subjects) && rec.subjects.length) {
        for (const sub of rec.subjects) {
          const sc = Number(sub && sub.score);
          if (Number.isFinite(sc)) subjectScores.push(sc);
        }
      } else {
        const sc = Number(rec.score);
        if (Number.isFinite(sc)) subjectScores.push(sc);
      }
    }
    const legacyScores = (Array.isArray(academics.semesterScores) ? academics.semesterScores : [])
      .map(Number)
      .filter((v) => Number.isFinite(v));
    const pool = subjectScores.length ? subjectScores : legacyScores;
    const avg = pool.length
      ? Math.round(pool.reduce((s, v) => s + v, 0) / pool.length)
      : null;
    const gpa = Number(academics.totalGpa);
    const failed = Number(academics.failedCourses) || 0;

    // 逐学期成绩清单：新结构取每学期 subjects 的均分与绩点，旧存档取 semesterScores 单项
    const semesterList = [];
    if (records.length) {
      records.forEach((rec, idx) => {
        if (!rec) return;
        const subs = Array.isArray(rec.subjects) ? rec.subjects : [];
        const scores = subs
          .map((x) => Number(x && x.score))
          .filter((v) => Number.isFinite(v));
        const mean = scores.length
          ? Math.round(scores.reduce((a, b) => a + b, 0) / scores.length)
          : null;
        // 学期绩点：引擎写的是 semesterGpa（旧数据可能叫 gpa），都没有就按科目绩点求平均
        const subGpas = subs
          .map((x) => Number(x && x.gpa))
          .filter((v) => Number.isFinite(v));
        let recGpa = Number(rec.semesterGpa);
        if (!Number.isFinite(recGpa)) recGpa = Number(rec.gpa);
        if (!Number.isFinite(recGpa) && subGpas.length) {
          recGpa = subGpas.reduce((a, b) => a + b, 0) / subGpas.length;
        }
        semesterList.push({
          label: '第 ' + (Number(rec.semester) || idx + 1) + ' 学期',
          score: mean,
          gpa: Number.isFinite(recGpa) ? recGpa : null,
          failed: Number(rec.failed) || 0,
          // 逐科明细：点这一行展开（老存档没有 subjects，就只显示学期汇总）
          subjects: subs.map((x) => ({
            name: (x && x.name) || '科目',
            score: Number(x && x.score),
            gpa: Number(x && x.gpa),
            passed: !(x && x.passed === false),
          })),
        });
      });
    } else if (legacyScores.length) {
      legacyScores.forEach((v, idx) => {
        semesterList.push({ label: '第 ' + (idx + 1) + ' 学期', score: v, gpa: null, failed: 0, subjects: [] });
      });
    }

    const bars = ATTRIBUTE_META.map((m) => {
      const val = Number(attrs[m.key]) || 0;
      const pct = Math.max(0, Math.min(100, (Math.max(0, val) / ATTR_DISPLAY_MAX) * 100));
      return h('div', { class: 'stat' }, [
        h('div', { class: 'stat__head' }, [
          h('span', { class: 'stat__name' }, [m.icon + ' ' + m.name]),
          h('span', { class: 'stat__value' }, [String(val)]),
        ]),
        h('div', { class: 'stat__track' }, [
          h('div', { class: 'stat__fill', style: 'width:' + pct + '%' }),
        ]),
      ]);
    });

    const cell = (k, v) => h('div', { class: 'vn-profile__cell' }, [
      h('div', { class: 'vn-profile__k' }, [k]),
      h('div', { class: 'vn-profile__v' }, [String(v)]),
    ]);
    let listEl = null;

    const body = [
      h('div', { class: 'vn-profile__head' }, [
        h('span', { class: 'vn-profile__avatar' }, [player.gender || '？']),
        h('div', {}, [
          h('div', { class: 'vn-profile__name' }, [player.name || '无名']),
          h('div', { class: 'vn-profile__sub' }, [findCollegeName(player.collegeId)]),
        ]),
      ]),
      h('div', { class: 'vn-profile__grid' }, bars),
      h('div', { class: 'vn-profile__tags' }, (player.tags || []).map((t) =>
        h('span', { class: 'pill pill--accent' }, [findTagName(t)])
      )),
      h('div', { class: 'vn-profile__meta' }, [
        cell('学年学期', semesterLabel(state.turn)),
        cell('回合', state.turn + ' / ' + maxTurn),
        cell('行动点', (state.actionPoints || 0) + ' / ' + apMax),
        cell('目前总绩点', Number.isFinite(gpa) && gpa > 0 ? gpa.toFixed(2) : '—'),
        cell('目前考试均分', avg == null ? '尚未考试' : avg),
        cell('挂科', failed + ' 门'),
      ]),
      h('div', { class: 'vn-score' }, [
        // 还没有期末成绩时渲染成静态标题：既不会点到一个不存在的列表，也不留「点了没反应」的按钮
        semesterList.length
          ? h('button', {
              class: 'vn-score__head',
              type: 'button',
              'aria-expanded': 'false',
              onclick: (e) => {
                const btn = e && e.currentTarget;
                const list = listEl;
                if (!list) return;
                const open = list.className.indexOf('is-collapsed') >= 0;
                list.className = 'vn-score__list' + (open ? '' : ' is-collapsed');
                if (btn) {
                  btn.className = 'vn-score__head' + (open ? ' is-open' : '');
                  btn.setAttribute('aria-expanded', open ? 'true' : 'false');
                }
              },
            }, [
              h('span', {}, ['各学期成绩和绩点']),
              h('span', { class: 'vn-score__arrow' }, ['▼']),
            ])
          : h('div', { class: 'vn-score__head vn-score__head--static' }, [
              '各学期成绩和绩点',
            ]),
        semesterList.length
          ? (listEl = h('div', { class: 'vn-score__list is-collapsed' }, semesterList.map((it) => {
              // 逐科成绩容器（默认收起；点学期行展开）
              const subsEl = h('div', { class: 'vn-score__subs' }, it.subjects.length
                ? it.subjects.map((sub) => h('div', {
                    class: 'vn-score__row vn-score__row--sub' + (sub.passed ? '' : ' is-fail'),
                  }, [
                    h('span', { class: 'vn-score__subname' }, [sub.name]),
                    h('span', { class: 'vn-score__val' }, [Number.isFinite(sub.score) ? sub.score + ' 分' : '—']),
                    Number.isFinite(sub.gpa)
                      ? h('span', { class: 'vn-score__gpa' }, ['绩点 ' + sub.gpa.toFixed(2)])
                      : null,
                    sub.passed ? null : h('span', { class: 'vn-score__fail' }, ['挂科']),
                  ]))
                : [h('p', { class: 'vn-score__empty' }, ['这学期没有逐科记录。'])]);

              const headEl = h('button', {
                class: 'vn-score__row vn-score__row--sem',
                type: 'button',
                'aria-expanded': 'false',
                title: it.subjects.length ? '展开这学期的逐科成绩' : '这次没有逐科记录',
                onclick: () => {
                  if (!it.subjects.length) return;
                  const open = subsEl.className.indexOf('is-open') >= 0;
                  subsEl.className = 'vn-score__subs' + (open ? '' : ' is-open');
                  headEl.className = 'vn-score__row vn-score__row--sem' + (open ? '' : ' is-open');
                  headEl.setAttribute('aria-expanded', open ? 'false' : 'true');
                },
              }, [
                h('span', { class: 'vn-score__caret' }, ['▸']),
                h('span', { class: 'vn-score__sem' }, [it.label]),
                h('span', { class: 'vn-score__val' }, [it.score == null ? '—' : it.score + ' 分']),
                it.gpa != null
                  ? h('span', { class: 'vn-score__gpa' }, ['绩点 ' + it.gpa.toFixed(2)])
                  : null,
                it.failed > 0
                  ? h('span', { class: 'vn-score__fail' }, ['挂 ' + it.failed + ' 门'])
                  : null,
              ]);

              return h('div', { class: 'vn-score__group' }, [headEl, subsEl]);
            })))
          : h('p', { class: 'vn-score__empty' }, ['还没有期末成绩记录。']),
      ]),
    ];

    mountOverlay(
      modalShell('角色信息', body, [
        h('button', { class: 'btn btn--secondary btn--block', onclick: () => closeOverlay() }, ['关闭']),
      ], true)
    );
  }

  function showBacklog() {
    if (!rootEl) return;
    closePanel();
    const lines = ui.history.slice(-80).reverse();
    const state = lastState || {};
    const logs = Array.isArray(state.log) ? state.log.slice(-12).reverse() : [];
    const body = [
      h('div', { class: 'vn-backlog' }, lines.length
        ? lines.map((l) => h('div', { class: 'vn-backlog__item' }, [
            h('span', { class: 'vn-backlog__who' }, [l.who || '旁白']),
            h('p', { class: 'vn-backlog__text' }, [l.text]),
          ]))
        : [h('p', { class: 'tiny muted' }, ['还没有可回放的对话。'])]),
      logs.length ? h('div', { class: 'vn-backlog__logs' }, [
        h('div', { class: 'vn-modal__lead' }, ['行动记录']),
        ...logs.map((t) => h('p', { class: 'tiny muted' }, ['· ' + t])),
      ]) : null,
    ];
    mountOverlay(
      modalShell('剧情回放', body, [
        h('button', { class: 'btn btn--secondary btn--block', onclick: () => closeOverlay() }, ['关闭']),
      ], true)
    );
  }

  function showSettings(settings, onSave) {
    if (!rootEl) return;
    closePanel();
    const s = settings || { seedDisplay: false, reduceMotion: false, lastSaveAt: 0 };
    let reduceMotion = !!s.reduceMotion;
    // ---- 声音（0–100）----
    let bgmVolume = Number.isFinite(Number(s.bgmVolume)) ? Math.max(0, Math.min(100, Math.round(Number(s.bgmVolume)))) : 60;
    let sfxVolume = Number.isFinite(Number(s.sfxVolume)) ? Math.max(0, Math.min(100, Math.round(Number(s.sfxVolume)))) : 80;

    function sliderRow(label, value, onChange) {
      const valueEl = h('span', { class: 'vn-slider__value' }, [value + '%']);
      const input = h('input', {
        class: 'vn-slider__input',
        type: 'range',
        min: '0',
        max: '100',
        step: '5',
        value: String(value),
        'aria-label': label,
        oninput: (e) => {
          const v = Number(e && e.target ? e.target.value : value);
          valueEl.textContent = v + '%';
          onChange(v);
        },
      });
      return h('div', { class: 'vn-setting vn-setting--slider' }, [
        h('div', { class: 'vn-setting__row' }, [
          h('div', { class: 'vn-setting__label' }, [label]),
          valueEl,
        ]),
        input,
      ]);
    }

    // 拖动即时生效（不必先点保存）
    function pushAudio() {
      if (callbacks.onAudioChange) callbacks.onAudioChange({ bgmVolume, sfxVolume });
    }

    const bgmRow = sliderRow('背景音乐', bgmVolume, (v) => { bgmVolume = v; pushAudio(); });
    const sfxRow = sliderRow('音效', sfxVolume, (v) => { sfxVolume = v; pushAudio(); });

    const chosen = resolveAppearanceId(ui.appearanceId);
    let appearanceId = typeof s.appearance === 'string' && s.appearance
      ? resolveAppearanceId(s.appearance)
      : chosen;

    // 语义：这一项就是「动效」。reduceMotion = true 表示动效关闭。
    const motionBtn = h('button', {
      class: 'vn-switch' + (reduceMotion ? '' : ' is-on'),
      onclick: () => {
        reduceMotion = !reduceMotion;
        const on = !reduceMotion;
        motionBtn.className = 'vn-switch' + (on ? ' is-on' : '');
        motionBtn.textContent = on ? '已开启' : '已关闭';
      },
    }, [reduceMotion ? '已关闭' : '已开启']);

    // 设置里换立绘也只列出与当前角色性别匹配的（没有存档时列出全部）
    const playerGender = lastState && lastState.player ? lastState.player.gender : '';
    const matched = playerGender
      ? APPEARANCES.filter((a) => a.gender === playerGender)
      : APPEARANCES;
    const roster = matched.length ? matched : APPEARANCES;
    if (!roster.some((a) => a.id === appearanceId)) {
      appearanceId = roster[0].id;
    }

    const optionNodes = [];
    const grid = h('div', { class: 'vn-opt-grid vn-opt-grid--tight' }, roster.map((app) => {
      const art = spriteArtStyle(app);
      const node = h('button', {
        class: 'vn-opt vn-opt--sm' + (app.id === appearanceId ? ' is-selected' : ''),
        onclick: () => {
          appearanceId = app.id;
          for (const n of optionNodes) n.className = 'vn-opt vn-opt--sm';
          node.className = 'vn-opt vn-opt--sm is-selected';
        },
      }, [
        h('span', { class: 'vn-opt__art' }, [
          art
            ? h('span', { class: 'vn-opt__art-img', style: art })
            : h('span', {
                class: 'vn-opt__art-tone',
                style: 'background:linear-gradient(160deg,' + app.c1 + ',' + app.c2 + ')',
              }),
        ]),
        h('span', { class: 'vn-opt__name' }, [app.name]),
      ]);
      optionNodes.push(node);
      return node;
    }));

    // 立绘只在对局中可换：标题页没有角色，换立绘没有意义
    const canPickAppearance = !!lastState;
    const body = [
      h('div', { class: 'vn-setting' }, [
        h('div', { class: 'vn-setting__label' }, ['动效']),
        motionBtn,
      ]),
      h('div', { class: 'vn-setting-group' }, [
        h('div', { class: 'vn-setting-group__title' }, ['声音']),
        bgmRow,
        sfxRow,
      ]),
      canPickAppearance
        ? h('div', { class: 'vn-setting' }, [
            h('div', { class: 'vn-setting__label' }, ['我的立绘']),
            grid,
          ])
        : null,
    ];
    mountOverlay(
      modalShell('系统设置', body, [
        h('button', {
          class: 'btn btn--primary btn--block',
          onclick: () => {
            ui.reduceMotion = reduceMotion;
            closeOverlay();
            // 先落盘设置，再同步立绘（两个函数都会写 scusim:settings，
            // 顺序反了会让后写的旧值把动效开关盖回去）
            if (onSave) onSave({ reduceMotion: reduceMotion, appearance: appearanceId, bgmVolume: bgmVolume, sfxVolume: sfxVolume });
            if (callbacks.onChangeAppearance) callbacks.onChangeAppearance(appearanceId);
          },
        }, ['保存']),
        h('button', { class: 'btn btn--secondary btn--block', onclick: () => closeOverlay() }, ['取消']),
      ], 'xl')
    );
  }

  // ---------------- 提示 ----------------
  /** 通用确认弹层：确认后执行 onConfirm，取消则什么都不做 */
  function showConfirm(opts) {
    if (!rootEl) return;
    const o = opts || {};
    mountOverlay(
      modalShell(
        o.title || '确认',
        [h('p', { class: 'vn-modal__lead' }, [o.message || ''])],
        [
          h('button', {
            class: 'btn btn--primary btn--block',
            onclick: () => {
              closeOverlay();
              if (o.onConfirm) o.onConfirm();
            },
          }, [o.confirmLabel || '确认']),
          h('button', {
            class: 'btn btn--secondary btn--block',
            onclick: () => closeOverlay(),
          }, [o.cancelLabel || '取消']),
        ],
        true
      )
    );
  }

  function showToast(msg, kind) {
    if (!msg || !rootEl) return;
    const toast = h('div', { class: 'vn-toast' + (kind ? ' vn-toast--' + kind : '') }, [String(msg)]);
    rootEl.appendChild(toast);
    if (typeof setTimeout === 'function') {
      setTimeout(() => {
        if (toast.parentNode) toast.parentNode.removeChild(toast);
      }, 2400);
    }
  }

  function showError(msg) {
    showToast(msg, 'danger');
  }

  /**
   * 非阻塞提示窗：居中的小卡片，「生活费到账」这类需要玩家明确看到的通知。
   * 不占 overlay 槽位、不挡点击，3.5 秒后自动消失（也可以点 × 关掉）。
   * @param {{title?:string, text?:string, icon?:string, tone?:string, duration?:number}} opts
   */
  function showNotice(opts) {
    if (!rootEl) return null;
    const o = opts || {};
    const node = h('div', {
      class: 'vn-notice' + (o.tone ? ' vn-notice--' + o.tone : ''),
      role: 'status',
      'aria-live': 'polite',
    }, [
      h('span', { class: 'vn-notice__icon' }, [o.icon || '🔔']),
      h('div', { class: 'vn-notice__body' }, [
        h('div', { class: 'vn-notice__title' }, [o.title || '提示']),
        o.text ? h('div', { class: 'vn-notice__text' }, [String(o.text)]) : null,
      ]),
      h('button', {
        class: 'vn-notice__close',
        type: 'button',
        'aria-label': '关闭提示',
        onclick: () => { if (node.parentNode) node.parentNode.removeChild(node); },
      }, ['×']),
    ]);
    rootEl.appendChild(node);
    if (typeof setTimeout === 'function') {
      setTimeout(() => {
        if (node.parentNode) node.parentNode.removeChild(node);
      }, o.duration || 3500);
    }
    return node;
  }

  /**
   * 每周账单提示窗：把「固定开销 / 生活费」合成一张卡，每周末弹一次。
   * 有生活费的那周标题是「生活费到账 +N」，否则是「本周固定开销 −N」。
   * @param {{turn?:number, fee?:number, allowance?:number, money?:number}} opts
   */
  function showWeeklyBill(opts) {
    const o = opts || {};
    const fee = Number(o.fee) || 0;
    const allowance = Number(o.allowance) || 0;
    const money = Number(o.money);
    const parts = [];
    if (fee > 0) parts.push('固定开销 −' + fee);
    if (allowance > 0) parts.push('生活费 +' + allowance);
    if (!parts.length) return null;
    const hasIncome = allowance > 0;
    const textParts = ['第 ' + (Number.isFinite(Number(o.turn)) ? Number(o.turn) : '?') + ' 周', parts.join(' · ')];
    if (Number.isFinite(money)) textParts.push('当前金钱 ' + money);
    return showNotice({
      icon: hasIncome ? '💰' : '💸',
      tone: hasIncome ? 'success' : 'info',
      title: hasIncome ? '生活费到账 +' + allowance : '本周固定开销 −' + fee,
      text: textParts.join(' · '),
    });
  }

  /**
   * 事件选项前置不足时的说明：优先显示在事件弹层里（不挡选项），
   * 没有事件弹层时退回 toast。
   */
  function showHint(msg) {
    if (!msg) return;
    if (eventHintEl && eventHintEl.parentNode) {
      eventHintEl.textContent = String(msg);
      eventHintEl.classList.add('is-on');
      if (eventHintTimer && typeof clearTimeout === 'function') clearTimeout(eventHintTimer);
      if (typeof setTimeout === 'function') {
        eventHintTimer = setTimeout(() => {
          if (eventHintEl) eventHintEl.classList.remove('is-on');
        }, 8000);
      }
      return;
    }
    showToast(String(msg), 'danger');
  }

  // ---------------- 对外接口 ----------------
  return {
    mount,
    render,
    showEvent,
    showHint,
    showExam,
    showEnding,
    showRelations,
    showError,
    showToast,
    showNotice,
    showWeeklyBill,
    showGallery,
    showSlots,
    showMap,
    showSettings,
    showBacklog,
    openMenu,
    closeOverlay,
    closeAllOverlays,
    startCreation,
    setAppearance(id) {
      ui.appearanceId = resolveAppearanceId(id);
      if (lastState) render(lastState, null);
    },
  };
}


