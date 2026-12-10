/**
 * 音频层自检：默认值、0–100 换算、静音、非法值回落、Node 环境安全。
 * 运行：node tests/verify_audio.mjs
 */
import fs from 'node:fs';
import { createAudio, bgmForLocation, DEFAULT_BGM, BGM_GAIN } from '../src/audio/audio.js';

let pass = 0;
let fail = 0;
const rows = [];

function ok(name, cond, detail) {
  if (cond) {
    pass += 1;
    rows.push('PASS  ' + name);
  } else {
    fail += 1;
    rows.push('FAIL  ' + name + (detail ? '  → ' + detail : ''));
  }
}

function eq(name, actual, expected) {
  ok(name, Object.is(actual, expected), 'actual=' + JSON.stringify(actual) + ' expected=' + JSON.stringify(expected));
}

// 1) Node 环境：没有 Audio 构造器也必须能安全创建
const audio = createAudio({});
const s0 = audio.getState();
eq('Node 下 supported=false', s0.supported, false);
eq('默认 BGM 60', s0.bgmVolume, 60);
eq('默认音效 80', s0.sfxVolume, 80);
eq('默认未静音', s0.muted, false);

// 2) 不做任何事就调播放：静默不抛错
let threw = false;
try {
  audio.playBgm('title');
  audio.playBgm('不存在的音轨');
  audio.playSfx('click');
  audio.stopBgm();
} catch {
  threw = true;
}
eq('无音频设备时 play 不抛错', threw, false);

// 3) 0–100 换算与夹取
eq('setBgmVolume(30)', audio.setBgmVolume(30), 30);
eq('setBgmVolume(180) 夹到 100', audio.setBgmVolume(180), 100);
eq('setBgmVolume(-20) 夹到 0', audio.setBgmVolume(-20), 0);
eq('setBgmVolume(非数字) 回默认 60', audio.setBgmVolume('abc'), 60);
eq('setSfxVolume(45)', audio.setSfxVolume(45), 45);

// 4) 静音开关
eq('setMuted(true)', audio.setMuted(true), true);
eq('静音后状态 muted=true', audio.getState().muted, true);
eq('setMuted(false)', audio.setMuted(false), false);

// 5) apply 批量套用（存档/设置里读出来的对象）
const applied = audio.apply({ bgmVolume: 25, sfxVolume: 95, muted: true });
eq('apply bgmVolume', applied.bgmVolume, 25);
eq('apply sfxVolume', applied.sfxVolume, 95);
eq('apply muted', applied.muted, true);

// 6) 缺字段时保留当前值，不炸
const partial = audio.apply({ sfxVolume: 10 });
eq('apply 只给 sfxVolume 时 bgm 不变', partial.bgmVolume, 25);
eq('apply sfxVolume 生效', partial.sfxVolume, 10);

// 7) 音轨表存在且是 mp3
ok('BGM 音轨表含 title/academic', !!audio.BGM_TRACKS.title && !!audio.BGM_TRACKS.academic);
ok('SFX 音轨表含 click/choice/toast', !!audio.SFX_TRACKS.click && !!audio.SFX_TRACKS.choice && !!audio.SFX_TRACKS.toast);
ok('音轨都是 mp3', Object.values(audio.BGM_TRACKS).every((f) => f.endsWith('.mp3')));

// 8) 注入假 Audio：验证真的把 volume 写到了元素上
const made = [];
class FakeAudio {
  constructor(src) {
    this.src = src;
    this.volume = 1;
    this.loop = false;
    this.paused = true;
    made.push(this);
  }
  play() {
    this.paused = false;
    return { catch() {} };
  }
  pause() {
    this.paused = true;
  }
}
const withAudio = createAudio({ Audio: FakeAudio });
withAudio.apply({ bgmVolume: 40, sfxVolume: 70, muted: false });
withAudio.playBgm('title');
eq('创建了 1 个 <audio>', made.length, 1);
eq('BGM 音量写入元素', made[0].volume, 0.4);
eq('BGM 循环开启', made[0].loop, true);
eq('BGM 路径正确', made[0].src, 'assets/audio/bgm/title.mp3');

withAudio.setBgmVolume(90);
eq('改音量后元素同步', made[0].volume, 0.9);

withAudio.playSfx('click');
eq('音效另起一个元素', made.length, 2);
eq('音效音量', made[1].volume, 0.7);
eq('音效不循环', made[1].loop, false);
eq('音效路径正确', made[1].src, 'assets/audio/sfx/click.wav');

withAudio.playSfx('toast');
eq('toast 音量按系数压低', Math.round(made[2].volume * 100) / 100, 0.21);
eq('toast 路径正确', made[2].src, 'assets/audio/sfx/toast.wav');

withAudio.setMuted(true);
eq('静音后 BGM 音量为 0', made[0].volume, 0);

withAudio.stopBgm();
eq('stopBgm 后处于暂停', made[0].paused, true);

// 9) 同一首 BGM 重复播放不会重建元素
const before = made.length;
withAudio.setMuted(false);
withAudio.playBgm('title');
withAudio.playBgm('title');
eq('重复播放同一首不重复创建', made.length, before + 1);

// 10) 季节 / 考试 / 结局音轨
ok('BGM 含五个地点曲', ['sports', 'daily', 'scenery', 'academic', 'default'].every((k) => !!audio.BGM_TRACKS[k]));
ok('BGM 含 exam/ending', !!audio.BGM_TRACKS.exam && !!audio.BGM_TRACKS.ending);
ok('SFX 含 bell/firework', !!audio.SFX_TRACKS.bell && !!audio.SFX_TRACKS.firework);
ok('SFX 含 income/expense', !!audio.SFX_TRACKS.income && !!audio.SFX_TRACKS.expense);
ok('到账/扣费音效文件存在', fs.existsSync('assets/audio/sfx/income.mp3') && fs.existsSync('assets/audio/sfx/expense.mp3'));
const billAudio = createAudio({ Audio: FakeAudio });
const billBefore = made.length;
billAudio.playSfx('income');
billAudio.playSfx('expense');
eq('到账/扣费各创建一个 <audio>', made.length, billBefore + 2);
ok('到账音效路径正确', made[billBefore].src === 'assets/audio/sfx/income.mp3');
ok('扣费音效路径正确', made[billBefore + 1].src === 'assets/audio/sfx/expense.mp3');
const seasonAudio = createAudio({ Audio: FakeAudio });
['sports', 'daily', 'scenery', 'academic', 'default', 'exam', 'ending'].forEach((k) => seasonAudio.playBgm(k));
ok('每条 BGM 映射都指向真实存在的文件',
  Object.values(audio.BGM_TRACKS).every((f) => fs.existsSync('assets/audio/bgm/' + f)),
  Object.values(audio.BGM_TRACKS).filter((f) => !fs.existsSync('assets/audio/bgm/' + f)).join(','));

// 11) 自动播放被拦：首次用户手势补播（本次修复的核心）
const handlers = {};
const fakeDoc = {
  addEventListener(type, fn) { (handlers[type] || (handlers[type] = [])).push(fn); },
  removeEventListener(type, fn) {
    const list = handlers[type] || [];
    const i = list.indexOf(fn);
    if (i >= 0) list.splice(i, 1);
  },
};
const gatedMade = [];
let blockPlay = true;
class GatedAudio {
  constructor(src) {
    this.src = src;
    this.volume = 1;
    this.loop = false;
    this.paused = true;
    this.calls = 0;
    gatedMade.push(this);
  }
  play() {
    this.calls += 1;
    this.paused = false;
    if (blockPlay) return Promise.reject(new Error('NotAllowedError'));
    return { catch() {} };
  }
  pause() { this.paused = true; }
}
const gated = createAudio({ Audio: GatedAudio, doc: fakeDoc });
gated.playBgm('title');
await Promise.resolve(); // 等 play() 的 rejected promise 走完 catch 回调
ok('被拦时挂了 pointerdown 监听', (handlers.pointerdown || []).length === 1);
ok('被拦时挂了 keydown 监听', (handlers.keydown || []).length === 1);
eq('被拦时只创建了 1 个元素', gatedMade.length, 1);
// 同名重复请求不应重复建元素（去重仍生效）
gated.playBgm('title');
eq('被拦后同名请求仍去重', gatedMade.length, 1);
// 首次手势：补播，强制重建元素
blockPlay = false;
handlers.pointerdown[0]();
eq('首次手势后重建元素补播', gatedMade.length, 2);
ok('补播的是记住的 title 曲', gatedMade[1].src === 'assets/audio/bgm/title.mp3', gatedMade[1].src);
ok('补播元素确实调用了 play', gatedMade[1].calls === 1);
eq('补播后监听已移除', (handlers.pointerdown || []).length + (handlers.keydown || []).length, 0);

// 12) 没有 doc 的环境（Node）不因补播逻辑抛错
const noDoc = createAudio({ Audio: FakeAudio });
let noDocThrew = false;
try {
  class RejectAudio extends FakeAudio {
    play() { return Promise.reject(new Error('blocked')); }
  }
  const r = createAudio({ Audio: RejectAudio });
  r.playBgm('title');
} catch {
  noDocThrew = true;
}
eq('无 doc 时被拦不抛错', noDocThrew, false);
ok('无 doc 时仍能正常播放', (() => { noDoc.playBgm('academic'); return noDoc.getState().playing === 'academic'; })());

// 13) 页面隐藏暂停 / 回前台恢复（visibilitychange）
const visHandlers = {};
const visDoc = {
  hidden: false,
  addEventListener(type, fn) { (visHandlers[type] || (visHandlers[type] = [])).push(fn); },
  removeEventListener() {},
};
const visMade = [];
class VisAudio {
  constructor(src) {
    this.src = src;
    this.volume = 1;
    this.loop = false;
    this.paused = true;
    this.calls = 0;
    visMade.push(this);
  }
  play() { this.calls += 1; this.paused = false; return { catch() {} }; }
  pause() { this.paused = true; }
}
const visAudio = createAudio({ Audio: VisAudio, doc: visDoc });
ok('创建时挂了 visibilitychange 监听', (visHandlers.visibilitychange || []).length === 1);
visAudio.playBgm('title');
eq('初始在播放', visMade[0].paused, false);
// 切后台：应暂停
visDoc.hidden = true;
visHandlers.visibilitychange[0]();
eq('隐藏后 BGM 暂停', visMade[0].paused, true);
// 多触发一次不应有副作用
visHandlers.visibilitychange[0]();
eq('重复隐藏仍暂停', visMade[0].paused, true);
// 回前台：应恢复播放，且不新建元素
visDoc.hidden = false;
visHandlers.visibilitychange[0]();
eq('回前台后 BGM 恢复', visMade[0].paused, false);
eq('恢复不重建元素', visMade.length, 1);
// 回到后台再切曲：新曲先不响，等回前台才播
visDoc.hidden = true;
visHandlers.visibilitychange[0]();
visAudio.playBgm('scenery');
eq('后台切曲先不播放', visMade[1].paused, true);
ok('后台切曲已建好元素', visMade.length === 2 && visMade[1].src === 'assets/audio/bgm/scenery.mp3', visMade[1] && visMade[1].src);
visDoc.hidden = false;
visHandlers.visibilitychange[0]();
eq('回前台后新曲开始播放', visMade[1].paused, false);
// stopBgm 后回前台不应误播
visAudio.stopBgm();
visDoc.hidden = true;
visHandlers.visibilitychange[0]();
visDoc.hidden = false;
visHandlers.visibilitychange[0]();
eq('stopBgm 后回前台不误播', visMade.length, 2);

// 14) 地点 → BGM 映射（音乐按地点切换，不按季节）
const locations = JSON.parse(fs.readFileSync('config/locations.json', 'utf8'));
const byId = (id) => (locations.list.find((l) => l.id === id) || {}).bgm;
eq('体育场(track) → sports', byId('track'), 'sports');
eq('望江体育场(wj_track) → sports', byId('wj_track'), 'sports');
eq('体育馆(gym) → sports', byId('gym'), 'sports');
eq('校门(gate) → daily', byId('gate'), 'daily');
eq('望江校门(wj_gate) → daily', byId('wj_gate'), 'daily');
eq('食堂(canteen) → daily', byId('canteen'), 'daily');
eq('望江食堂(wj_canteen) → daily', byId('wj_canteen'), 'daily');
eq('社团活动中心(clubroom) → daily', byId('clubroom'), 'daily');
eq('不高山(hill) → scenery', byId('hill'), 'scenery');
eq('长桥(bridge) → scenery', byId('bridge'), 'scenery');
eq('教学楼(college) → academic', byId('college'), 'academic');
eq('望江教学楼(wj_college) → academic', byId('wj_college'), 'academic');
eq('文科楼(humanities) → academic', byId('humanities'), 'academic');
eq('图书馆(library) → academic', byId('library'), 'academic');
eq('宿舍(dorm) 未配置 → 默认 default', bgmForLocation(locations, 'dorm'), 'default');
eq('商业街(street) 未配置 → 默认 default', bgmForLocation(locations, 'street'), 'default');
eq('未知地点 → 默认 default', bgmForLocation(locations, '不存在的山'), 'default');
eq('没有 config 时 → 默认 default', bgmForLocation(undefined, 'track'), 'default');
eq('DEFAULT_BGM 就是 default', DEFAULT_BGM, 'default');
// 2026-12-09 规范化：键名与文件名一致，按用途命名
eq('title 键指向 title.mp3', audio.BGM_TRACKS.title, 'title.mp3');
eq('academic（教学区）键指向同名文件', audio.BGM_TRACKS.academic, 'academic.mp3');
eq('sports（运动区）键指向同名文件', audio.BGM_TRACKS.sports, 'sports.mp3');
eq('daily（生活区）键指向同名文件', audio.BGM_TRACKS.daily, 'daily.mp3');
eq('scenery（风景）键指向同名文件', audio.BGM_TRACKS.scenery, 'scenery.mp3');
eq('default（默认）键指向同名文件', audio.BGM_TRACKS.default, 'default.mp3');
eq('exam/ending 未改', audio.BGM_TRACKS.exam + '/' + audio.BGM_TRACKS.ending, 'exam.mp3/ending.mp3');
ok('闲置音频都在 unused 子目录里', ['autumn.mp3', 'spring.mp3', 'summer.mp3', 'winter.mp3', 'Hollidays.mp3'].every((f) => fs.existsSync('assets/audio/bgm/unused/' + f)));
ok('bgm 根目录只剩在用曲目', fs.readdirSync('assets/audio/bgm').filter((f) => f.endsWith('.mp3')).sort().join(',') === ['academic', 'daily', 'default', 'ending', 'exam', 'scenery', 'sports', 'title'].map((n) => n + '.mp3').sort().join(','));
ok('每个地点都配了合法 bgm 键', locations.list.every((l) => Object.prototype.hasOwnProperty.call(audio.BGM_TRACKS, l.bgm)));
ok('bgm 指向的文件都存在', locations.list.every((l) => fs.existsSync('assets/audio/bgm/' + audio.BGM_TRACKS[l.bgm])));

// 15) 单曲音量系数：运动区（sports）压低，其他曲不受影响
{
  const g = createAudio({ Audio: FakeAudio });
  g.apply({ bgmVolume: 50, sfxVolume: 70, muted: false });
  const i0 = made.length;
  g.playBgm('sports');
  eq('运动区曲音量 = 50% × 0.6', Math.round(made[i0].volume * 100) / 100, 0.3);
  g.setBgmVolume(100);
  eq('调总音量后仍保留单曲系数', Math.round(made[i0].volume * 100) / 100, 0.6);
  const i1 = made.length;
  g.playBgm('scenery');
  eq('其他曲不受系数影响', Math.round(made[i1].volume * 100) / 100, 1);
  eq('BGM_GAIN 只配了 sports', Object.keys(BGM_GAIN).join(','), 'sports');
}

console.log(rows.join('\n'));
console.log('\n总计 ' + (pass + fail) + ' 项，PASS ' + pass + '，FAIL ' + fail);
if (fail > 0) process.exitCode = 1;
