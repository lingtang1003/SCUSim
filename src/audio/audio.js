/**
 * 音频层（背景音乐 + 音效）。
 *
 * 设计要点：
 *  - 模块顶层【不访问 DOM / window】，Node 里 import 不抛错（测试会直接 import 本文件）。
 *  - 浏览器里用 <audio> 播放，音量分「背景音乐」和「音效」两路，各自可调 0–100。
 *  - 资源文件还没放进来时（或没装音频设备）全部静默降级：不报错、不影响游戏。
 *  - 自动播放策略：页面刚加载时浏览器会拦下有声播放；被拦时记住目标曲子，
 *    在首次用户手势（pointerdown / keydown）时补播，绕开去重重新播放当前该响的那首。
 *  - 页面最小化/切后台（visibilitychange）时暂停 BGM，回到前台再恢复。
 *
 * 资源约定（把文件按下面的名字放进对应目录即可自动生效；文件名含空格也可以）：
 *   assets/audio/bgm/title.mp3       标题页
 *   assets/audio/bgm/academic.mp3    教学楼 / 文科楼 / 图书馆
 *   assets/audio/bgm/sports.mp3      体育场 / 体育馆
 *   assets/audio/bgm/daily.mp3       校门 / 食堂 / 社团活动中心
 *   assets/audio/bgm/scenery.mp3     不高山 / 长桥
 *   assets/audio/bgm/default.mp3     默认曲（没有其他音乐对应时）
 *   assets/audio/bgm/exam.mp3        学期结算
 *   assets/audio/bgm/ending.mp3      结局
 *   assets/audio/sfx/click.wav     按钮、选项卡
 *   assets/audio/sfx/choice.wav    确认选项
 *   assets/audio/sfx/toast.wav     提示音
 *   assets/audio/sfx/bell.wav      进入下一周
 *   assets/audio/sfx/firework.wav  结局
 *   assets/audio/sfx/income.mp3    生活费到账
 *   assets/audio/sfx/expense.mp3   固定开销扣除
 *
 * 缺哪个文件，就只是那一个音不响，其余照常。
 */

const BGM_DIR = 'assets/audio/bgm/';
const SFX_DIR = 'assets/audio/sfx/';

/** 逻辑音轨名 → 文件名。想换曲子只改这里。 */
/* 局内 BGM 按【地点】切换：映射写在 config/locations.json 每个地点的 bgm 字段，
   由 bgmForLocation() 解析；没配 bgm 的地点一律落到 DEFAULT_BGM。
   文件名与键同名，一一对应，改曲子只需换文件或改这一行。 */
const BGM_TRACKS = {
  title: 'title.mp3',          // 标题页 / 创建角色
  academic: 'academic.mp3',    // 教学楼 / 文科楼 / 图书馆（教学区）
  sports: 'sports.mp3',        // 体育场 / 体育馆（运动区）
  daily: 'daily.mp3',          // 校门 / 食堂 / 社团活动中心（生活区）
  scenery: 'scenery.mp3',      // 不高山 / 长桥（校园风景）
  default: 'default.mp3',      // 默认（没有其他音乐对应时）
  exam: 'exam.mp3',            // 学期结算 / 期末
  ending: 'ending.mp3',        // 结局
};

/** 没有匹配到地点音乐时用这首。 */
export const DEFAULT_BGM = 'default';

/** 单曲音量系数（乘在 BGM 总音量上），用来压低偏响的曲子；未列出的按 1 处理。 */
export const BGM_GAIN = {
  sports: 0.6,   // 运动区曲，原曲偏响，压到六成
};

/**
 * 地点 → BGM 键。查 config/locations.json 的 list[].bgm，找不到或写错就回 DEFAULT_BGM。
 * @param {object} locations locations.json 的对象（含 list）
 * @param {string} locationId 当前地点 id（state.player.location）
 * @returns {string} BGM_TRACKS 的键
 */
export function bgmForLocation(locations, locationId) {
  const list = (locations && locations.list) || [];
  const id = String(locationId || '');
  const hit = list.find((loc) => loc && loc.id === id);
  const key = hit && hit.bgm;
  return BGM_TRACKS[key] ? key : DEFAULT_BGM;
}

const SFX_TRACKS = {
  click: 'click.wav',
  choice: 'choice.wav',
  toast: 'toast.wav',
  bell: 'bell.wav',        // 下课铃：进入下一周
  firework: 'firework.wav',// 烟花：结局
  income: 'income.mp3',    // 生活费到账
  expense: 'expense.mp3',  // 固定开销扣除
};

/** 单个音效的音量系数（乘在 sfx 音量上），用来压低偏刺耳/偏响的音；未列出的按 1 处理。 */
const SFX_GAIN = {
  toast: 0.3, // 提示音偏尖，压低到三成
};

const DEFAULT_VOLUME = { bgm: 0.6, sfx: 0.8 };

function clamp01(v, fallback) {
  const n = Number(v);
  if (!Number.isFinite(n)) return fallback;
  return Math.min(1, Math.max(0, n));
}

/**
 * @param {object} [ctx] { doc?, Audio? } —— 方便测试注入假实现
 * @returns {object} 音频控制器
 */
export function createAudio(ctx) {
  const scope = ctx || {};
  const doc = scope.doc || (typeof globalThis !== 'undefined' ? globalThis.document : undefined);
  const AudioCtor =
    scope.Audio ||
    (typeof globalThis !== 'undefined' && typeof globalThis.Audio === 'function' ? globalThis.Audio : null);

  let bgmVolume = DEFAULT_VOLUME.bgm;
  let sfxVolume = DEFAULT_VOLUME.sfx;
  let muted = false;

  let bgmEl = null;
  let bgmName = '';
  let desiredBgm = '';      // 最近一次请求的 BGM 逻辑名（被拦时据此补播）
  let pendingUnlock = false;// 有播放被自动播放策略拦下，等待首次用户手势
  let unlockBound = false;  // 是否已挂首次手势补播监听
  let onUnlockGesture = null;
  let pausedByHidden = false; // 是否因页面最小化/切后台而暂停（只在恢复时据此恢复）
  let bgmGain = 1;          // 当前这首曲子的音量系数（见 BGM_GAIN）

  function canPlay() {
    return !!AudioCtor && (muted ? false : true);
  }

  function effective(kind) {
    if (muted) return 0;
    return kind === 'bgm' ? bgmVolume : sfxVolume;
  }

  function makeEl(src, loop, volume) {
    if (!AudioCtor) return null;
    try {
      // 文件名里可能带空格（历史文件留下过），URL 里要编码成 %20，
      // 否则部分浏览器/静态服务器会 404。现在的曲名已无空格，这里只是兜底。
      const el = new AudioCtor(encodeURI(src));
      el.loop = !!loop;
      el.volume = volume;
      el.preload = 'auto';
      return el;
    } catch {
      return null;
    }
  }

  /** 首次用户手势到达时，把被自动播放策略拦下的那首曲子补播出来。 */
  function bindUnlock() {
    if (unlockBound || !doc || typeof doc.addEventListener !== 'function') return;
    unlockBound = true;
    onUnlockGesture = () => {
      if (typeof doc.removeEventListener === 'function' && onUnlockGesture) {
        doc.removeEventListener('pointerdown', onUnlockGesture, true);
        doc.removeEventListener('keydown', onUnlockGesture, true);
      }
      unlockBound = false;
      onUnlockGesture = null;
      if (!pendingUnlock) return;
      pendingUnlock = false;
      // 强制重建并播放：同名曲子会被 playBgm 的去重挡掉，这里必须 force
      const key = desiredBgm || bgmName || 'title';
      startBgm(key, true);
    };
    doc.addEventListener('pointerdown', onUnlockGesture, true);
    doc.addEventListener('keydown', onUnlockGesture, true);
  }

  /** 页面最小化/切后台时暂停 BGM，回到前台再恢复；只影响当前这首，不动解锁补播状态。 */
  function bindVisibility() {
    if (!doc || typeof doc.addEventListener !== 'function') return;
    doc.addEventListener('visibilitychange', () => {
      if (!bgmEl) return; // 没有在播的曲子，无需处理
      const hidden = typeof doc.hidden === 'boolean' ? doc.hidden : false;
      if (hidden) {
        if (!bgmEl.paused) {
          try {
            bgmEl.pause();
          } catch {
            /* 静默 */
          }
        }
        pausedByHidden = true;
      } else if (pausedByHidden) {
        pausedByHidden = false;
        try {
          const p = bgmEl.play();
          if (p && typeof p.catch === 'function') p.catch(() => {});
        } catch {
          /* 静默 */
        }
      }
    });
  }
  bindVisibility();

  function startBgm(key, force) {
    if (!force && bgmName === key && bgmEl) return;
    stopBgm();
    bgmName = key;
    bgmGain = BGM_GAIN[key] != null ? BGM_GAIN[key] : 1;
    bgmEl = makeEl(BGM_DIR + BGM_TRACKS[key], true, effective('bgm') * bgmGain);
    if (!bgmEl) return;
    const el = bgmEl;
    // 页面在后台时切曲：建好元素但先不响，等回到前台再恢复
    if (doc && typeof doc.hidden === 'boolean' && doc.hidden) {
      pausedByHidden = true;
      return;
    }
    try {
      const p = el.play();
      if (p && typeof p.catch === 'function') {
        p.catch(() => {
          // 被浏览器拦下时别再静默了：记下来，等首次手势补播
          if (el !== bgmEl) return; // 已被更新的播放请求取代
          pendingUnlock = true;
          bindUnlock();
        });
      }
    } catch {
      pendingUnlock = true;
      bindUnlock();
    }
  }

  function playBgm(name) {
    const key = BGM_TRACKS[name] ? name : DEFAULT_BGM;
    desiredBgm = key;
    startBgm(key, false);
  }

  function stopBgm() {
    if (bgmEl) {
      try {
        bgmEl.pause();
        bgmEl.currentTime = 0;
      } catch {
        /* 静默 */
      }
    }
    bgmEl = null;
    bgmName = '';
    pendingUnlock = false;
    pausedByHidden = false;
  }

  function playSfx(name) {
    const key = SFX_TRACKS[name] ? name : 'click';
    if (!canPlay()) return;
    const gain = SFX_GAIN[key] != null ? SFX_GAIN[key] : 1;
    const el = makeEl(SFX_DIR + SFX_TRACKS[key], false, effective('sfx') * gain);
    if (!el) return;
    try {
      const p = el.play();
      if (p && typeof p.catch === 'function') p.catch(() => {});
    } catch {
      /* 静默 */
    }
  }

  /** 0–100 的整数，外部（设置面板）直接用这个单位。 */
  function setBgmVolume(percent) {
    bgmVolume = clamp01(Number(percent) / 100, DEFAULT_VOLUME.bgm);
    if (bgmEl) bgmEl.volume = effective('bgm') * bgmGain;
    return Math.round(bgmVolume * 100);
  }

  function setSfxVolume(percent) {
    sfxVolume = clamp01(Number(percent) / 100, DEFAULT_VOLUME.sfx);
    return Math.round(sfxVolume * 100);
  }

  function setMuted(on) {
    muted = !!on;
    if (bgmEl) bgmEl.volume = effective('bgm') * bgmGain;
    if (!muted) {
      try {
        if (bgmEl && bgmEl.paused) {
          const p = bgmEl.play();
          if (p && typeof p.catch === 'function') p.catch(() => {});
        }
      } catch {
        /* 静默 */
      }
    }
    return muted;
  }

  function getState() {
    return {
      bgmVolume: Math.round(bgmVolume * 100),
      sfxVolume: Math.round(sfxVolume * 100),
      muted: muted,
      playing: bgmName,
      supported: !!AudioCtor,
    };
  }

  /** 从存档/设置对象里一次性套用（缺字段用默认值）。 */
  function apply(raw) {
    const s = raw || {};
    if (s.bgmVolume !== undefined) bgmVolume = clamp01(Number(s.bgmVolume) / 100, DEFAULT_VOLUME.bgm);
    if (s.sfxVolume !== undefined) sfxVolume = clamp01(Number(s.sfxVolume) / 100, DEFAULT_VOLUME.sfx);
    if (s.muted !== undefined) muted = !!s.muted;
    if (bgmEl) bgmEl.volume = effective('bgm') * bgmGain;
    return getState();
  }

  return {
    playBgm,
    stopBgm,
    playSfx,
    setBgmVolume,
    setSfxVolume,
    setMuted,
    getState,
    apply,
    BGM_TRACKS,
    SFX_TRACKS,
    doc: doc,
  };
}
