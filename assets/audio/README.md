# 音频（assets/audio/）

设置面板里的「背景音乐 / 音效」两个滑块控制这里的文件；**没放文件也不会报错**，只是没声音。

## 目录约定

`bgm/` 下只放在用的曲目，**文件名 = 用途 = 逻辑键**，一一对应，看到名字就知道在哪个场景响：

| 文件 | 用途 | 什么时候响 |
|---|---|---|
| `bgm/title.mp3` | 标题页 / 创建角色 | 打开游戏、回到主页 |
| `bgm/academic.mp3` | 教学区 | 教学楼、文科楼、图书馆 |
| `bgm/sports.mp3` | 运动区（音量×0.6） | 二号体育场、望江体育场、体育馆 |
| `bgm/daily.mp3` | 生活区 | 校门、食堂、社团活动中心 |
| `bgm/scenery.mp3` | 校园风景 | 不高山、长桥 |
| `bgm/default.mp3` | 默认曲 | 没有其他音乐对应时（宿舍、商业街等） |
| `bgm/exam.mp3` | 学期结算 | 弹出期末成绩单时，关闭后回到当前地点曲 |
| `bgm/ending.mp3` | 结局 | 结局弹窗 |
| `sfx/click.wav` | 按钮、选项卡 | 点击时 |
| `sfx/choice.wav` | 确认选项 | 选择行动 / 事件选项 |
| `sfx/toast.wav` | 提示 | 弹 toast 时（音量压到 0.3） |
| `sfx/bell.wav` | 下课铃 | 进入下一周 |
| `sfx/firework.wav` | 烟花 | 结局弹窗 |
| `sfx/income.mp3` | 生活费到账 | 周账单里有到账时 |
| `sfx/expense.mp3` | 固定开销 | 周账单只有扣费时 |

`bgm/unused/` 是**暂不启用**的备用曲，代码不会引用，留着以后换曲用：旧的按季节版本 `spring/summer/autumn/winter.mp3`、旧标题曲 `theme-old.mp3`，以及未分配场景的 `Hollidays.mp3`。想启用某首，直接把文件挪回 `bgm/` 并改 `BGM_TRACKS` 那一行即可。

## 局内 BGM 按地点切换

映射写在 `config/locations.json` 每个地点的 `bgm` 字段（值就是 `BGM_TRACKS` 的键，键名与文件名一致），切换地点立即换曲：

| 地点 | bgm 键 | 实际播放 |
|---|---|---|
| 二号体育场 `track`、望江体育场 `wj_track`、体育馆 `gym` | `sports` | sports.mp3 |
| 校门 `gate`/`wj_gate`、食堂 `canteen`/`wj_canteen`、社团活动中心 `clubroom` | `daily` | daily.mp3 |
| 不高山 `hill`、长桥 `bridge` | `scenery` | scenery.mp3 |
| 教学楼 `college`/`wj_college`、文科楼 `humanities`、图书馆 `library` | `academic` | academic.mp3 |
| 宿舍 `dorm`/`wj_dorm`、商业街 `street`（以及任何未配置的地点） | `default`（默认） | default.mp3 |

`src/audio/audio.js` 的 `bgmForLocation(locations, locationId)` 负责查表，查不到就回 `DEFAULT_BGM = 'default'`；
`src/main.js` 的 `bgmForState()` 在每次渲染与换地点时调用它。考试/结局弹窗结束时也回到当前地点曲。

> 注意：`src/ui/ui.js` 的 `SEASON_CYCLE` 只影响界面季节配色与 HUD 上的「第 N 周 · 秋」，与 BGM 无关，别再按季节改音乐。

## 体积

`bgm/` 在用曲目共约 **32 MB**（单曲 3–7 MB），`bgm/unused/` 另有约 **26 MB** 备用。浏览器只加载当前这一首，所以首屏只拉 `title.mp3`，换地点时才拉对应曲目。
要压到 1 MB/首需要 ffmpeg 重编码（本机暂未安装）：

```bash
ffmpeg -i in.mp3 -codec:a libmp3lame -b:a 96k -ac 1 out.mp3
```

音效是 22.05 kHz 单声道 wav：`bell` 1.2 MB、`firework` 1.2 MB；`click/choice/toast` 是合成的短音（2–7 KB）。

## 音量与静音

- 两个滑块都是 0–100，拖动即时生效，保存后写入设置（`scusim:settings`）随下次启动恢复；
- 内部把 0–100 换算成 `<audio>.volume` 的 0–1；
- 浏览器禁止自动播放时，BGM 会静默失败，等玩家第一次点击后即可正常播放；
- **单曲音量系数**：`audio.js` 的 `BGM_GAIN` 会给某几首乘一个系数，用来压低偏响的曲子（现在只有 `sports` = 0.6，即运动区曲只按总音量的六成播）。想再压低就改这个数，不用重编 mp3。

## 已做的音频处理

- `default.mp3`（默认曲）开头原有约 1.8 秒近乎无声的渐入，已裁掉 2.55 秒，现在从第 0 秒起就有声音（`-c copy` 无损裁剪，时长 2:30 → 2:28）。

## 代码位置

`src/audio/audio.js` —— 纯逻辑、顶层不碰 DOM，Node 里可以直接 import 测试；浏览器里用 `<audio>` 播放。
接线在 `src/main.js`：`bgmForState()` 按地点选曲（每次渲染、每次换地点），考试/结局弹窗换曲，进入下一周的铃声。