# SCUSim · UI 视觉与交互规范（视觉小说形态）

> 对应代码：`src/ui/ui.js`（表现层） + `css/style.css`（皮肤）
> 归属：C · 表现层。红线不变：**UI 零 import、只读 state、状态变更只经 callbacks**。
> 素材契约见 `assets/README.md`。

---

## 1. 一句话定位

从"表单式数值游戏"改成**橙光式视觉小说**：全屏场景 + 立绘 + 底部对话框 + 中央选项条 + 右侧菜单抽屉。
所有 40 回合的玩法（行动点、事件、考试、结局）都保留，只是换成"读故事 → 做选择"的表达。

**配色（红 · 白为主，黑为辅）**：强调色统一为川大红 `--red #b3121a`；面板/选项底/标题卡/抽屉都是白纸
（`#fff` / `rgba(255,255,255,.88)`）；黑色只用于正文（`--ink #1a1414`）和极细的分隔线（`--hair`）。
**行动选项 = 白底圆角块 + 黑字 + 红色菱形标记**，悬停整块变红。为了不让相邻选项之间糊出一片灰雾，
按钮投影收敛到 `0 2px 6px rgba(0,0,0,.14)`（早期版本用 26px 大投影，在 14px 间隙里叠成了灰带线）。
新增/覆盖的配色集中在 `css/style.css` 末尾的「19. 主题皮肤（红·白为主 / 黑为辅）」，改配色只需动那一段。

---

## 2. 界面清单

| 界面 | 入口 | 结构 | 关键类名 |
|---|---|---|---|
| 标题页 | 启动 / 返回主页 | 徽记 + 标题 + 竖排菜单 + 导入存档 | `.vn-title` `.vn-menu-btn` |
| 创建角色（6 步） | 开始新游戏 | 左：立绘预览 + 角色摘要；右：步骤表单 | `.vn-create` `.vn-step` `.vn-opt` `.vn-tag` |
| 主舞台 | 新游戏 / 读档 | 背景层 + 立绘 + HUD + 选项条（2 列 × 3 行）+ 对话框 | `.vn-stage` `.vn-sprite` `.vn-hud` `.vn-choices` `.vn-dialogue` |
| 事件弹层 | 回合触达事件 | 暗化场景 + 事件名 + 选项 + 对话框正文 | `.vn-event` `.vn-choices--event` |
| 结局 | 第 40 回合 | 整屏渐变 + 结局卡 + 属性回顾 | `.vn-ending` |
| 菜单抽屉 | HUD ☰ | 右侧玻璃面板：保存/读取/回放/设置/商城 | `.vn-drawer` `.vn-scrim` |
| 剧情回放 | HUD 📖 / 抽屉 | 对话历史 + 行动记录 | `.vn-modal` `.vn-backlog` |
| 结局图鉴 | 标题页 | 已解锁/未解锁列表 | `.vn-gallery` |
| 系统设置 | 标题页 / 抽屉 | 动效开关 + 音量 + 换立绘 | `.vn-setting` `.vn-switch` `.vn-slider__input` |

---

## 3. 主舞台的分层（z 轴）

```
.vn-bg            固定铺满：__paint（渐变兜底）→ __art（美术图）→ __veil（氛围/压暗）
.vn-sprite        左下角立绘（无图时显示虚线占位框）
.vn-hud           顶栏：回合 / 学期 / 行动点 …… 场景名 / 💾 📖 ☰
.vn-choices       底部上方的行动条（AP=0 时只剩红色「进入下一周」）
.vn-dialogue      底部对话框：说话人牌 + 正文 + 效果 chips + ▼
.vn-event         事件弹层（挂在 .vn-stage 内，z-index 60）
```

**事件弹层期间不锁面板**：`.vn-event` 挂在 `.vn-stage` 里，HUD 的 `z-index` 比它高一级
（`.vn-stage.is-event .vn-hud { z-index: calc(var(--z-event) + 10) }`），所以选事件时
💾 存档、💗 关系、📖 回放、☰ 菜单、地点胶囊都还能点；面板（`--z-overlay: 100`，挂在 rootEl）
叠在事件层之上，关掉面板回到同一事件继续选，事件层不会被拆掉。
事件本身不可 `Esc` 关闭（`overlayDismissible = false`），只能靠选项结算或读档离开。

> 实现：`src/ui/ui.js` 的 `mountOverlay(..., { event: true })` 与 `closePanel()` / `closeAllOverlays()`。

**选项条布局**：6 个基础行动固定 **2 列 × 3 行**（`.vn-choices` 用 grid，整体居中偏右，给左侧立绘让位；
`left: 57%`）。AP 用尽时红色「进入下一周」跨两列（`grid-column: 1 / -1`）。
**突发事件的选项不受此影响**：`.vn-choices--event` 强制单列，居中显示在对话框上方。
窄屏（≤560px）时两列布局整体移到顶部，避免压住立绘的脸。

行动 → 背景的映射在 `ACTION_SCENE`，每个键对应一个**背景池**（`SCENES[key].files`），
点一次行动从池里取一张：同回合内逐张轮换不重复，换回合起点会变（`pickScene(key, turn, seq)`，
FNV-1a 哈希取偏移 + 序号步进，不依赖随机源，可复现）。每张图自带地点标签与旁白。

| 行动 | 场景键 | 池内图片 |
|---|---|---|
| 上课学习 `study` | classroom | library / classroom-screen / classroom-empty / classroom-podium / corridor |
| 社团活动 `club` | clubroom | activity-wall / plaza-flowerbed / corridor |
| 体育锻炼 `exercise` | track | field-track / gym-badminton / lawn-pavilion |
| 兼职赚钱 `parttime` | store | metro-platform / metro-escalator |
| 社交娱乐 `socialize` | street | hotpot / bar-live / canteen |
| 休息放松 `rest` | dorm | dusk-road / river-bridge / lawn-pavilion / avenue |

（文件都在 `assets/bg/`，扩展名 `.jpg`；标题页固定用 gate（老校门封面），每周开场用 campus 池 6 张。）

立绘（`APPEARANCES`）：男生 `m_short1` / `m_short2` / `m_short3`（短发男生1~3）；女生
`f_long` / `f_long2` / `f_long3`（长发女生1~3）与 `f_short1` / `f_short2` / `f_short3`（短发女生1~3），
文件在 `assets/char/*.webp`。创建第 6 步与设置里都**只列出与角色性别匹配的立绘**
（女生默认选中长发女生1，男生默认选中短发男生1）。

> 每次点击行动：切背景 → 台词换成该场景的旁白 → 对话框右侧显示本次属性变化 chips。

---

## 4. 状态与数据流

```
main.js（唯一协调层）
  ├─ 持有 state / rng
  ├─ render(state, { availability, actionId, actionSeq })
  │     └─ UI 只读：切场景、写台词、渲染选项
  └─ callbacks：onAction / onAdvance / onResolveEvent / onSave / onLoadGame
                onChangeAppearance / onExport / onImport / onOpenMenu ...
```

UI 内部视图状态（**不是** GameState，不参与结算、不进存档）：
`appearanceId / scene / speaker / text / effects / history / reduceMotion`。

唯一写进 GameState 的外观字段：`player.appearance`，由 `main.js` 在
`onNewGame` / `onChangeAppearance` 时写入（纯展示，不参与任何公式）。

---

## 5. 交互与可访问性

- 所有可点击元素都是原生 `<button>`；`aria-label` 标注图标按钮（💾 / 📖 / ☰）。
- `Esc` 关闭任意弹层（菜单抽屉 / 弹层 / 设置）。
- 设置里的「动效」开关（默认开启）= 关掉时 `documentElement.classList += reduce-motion`，
  UI 的打字机与 CSS 动画都会同时关掉；系统级 `prefers-reduced-motion` 也尊重。
- 焦点环：`focus-visible` 双层高亮，深色场景上仍清晰。
- 对话框正文 `19px / 1.95`，正文最小高度 2.6em，避免单行时抖动。

---

## 6. 响应式断点

| 断点 | 变化 |
|---|---|
| ≥ 881px | 创建页左右两栏；立绘 380px；选项条 430px |
| ≤ 880px | 创建页单栏（预览横排）；立绘 300px；字号降一档 |
| ≤ 560px | HUD 折行、只留行动点圆点；隐藏立绘占位框；对话框 96vw；选项条 88vw |
| 高度 ≤ 640px | 选项条最大高 42vh，对话框压缩 |

---

## 7. 改皮肤 / 加内容的最小改法

| 想改什么 | 改哪里 |
|---|---|
| 配色、玻璃拟态、圆角、阴影 | `css/style.css` §1 设计令牌 + 文末「19. 主题皮肤（红·黑·白）」 |
| 场景渐变兜底 | `css/style.css` `.vn-scene--<key>` |
| 台词、旁白、行动效果文案 | `src/ui/ui.js` 的 `ACTION_FLAVOR` / `WEEK_LINES` |
| 行动 → 背景映射 | `src/ui/ui.js` 的 `ACTION_SCENE` |
| 立绘列表 | `src/ui/ui.js` 的 `APPEARANCES` |
| 背景/立绘图片 | `assets/bg/`、`assets/char/`（见 `assets/README.md`） |
| 菜单项（如新开"商城"） | `src/ui/ui.js` 的 `openMenu()` 列表 |

> 不要为了加内容去改 `src/core/**`、`src/events/**`：台词与场景都是表现层数据。

---

## 8. 还没做的（下一轮可加）

1. **声音**：BGM / 点击音 / 打字音（需要 `assets/audio/` 与一次用户交互后才能播放）。
2. **CG 鉴赏**：事件插图单独成册，和图鉴并列。
3. **自动播放 / 快进**：对话框控制行（Auto / Skip）。
4. **多存档槽位**：目前是单槽自动存档 + 手动保存。
5. **更多立绘 / 场景**：新增人物与场景只需改 `APPEARANCES` / `SCENES` 并放图（见 `assets/README.md`）。



---

## 配色与动效（2026 版）

**色彩体系**：红（主） · 白（面） · 黑（次）。完整定义见 [`docs/DESIGN.md`](DESIGN.md)。

| 角色 | 令牌 | 用途 |
|---|---|---|
| 主红 | `--red` `#b3121a` | 主操作、名牌、选中、关键数字 |
| 亮红 / 深红 | `--red-bright` / `--red-deep` | 渐变两端、描边 |
| 白 / 暖白 | `--paper` / `--paper-2` | 面板、卡片、对话框 |
| 墨黑 / 中墨 / 淡墨 | `--ink` / `--ink-2` / `--ink-3` | 正文 / 说明 / 占位 |
| 发丝线 | `--hair` | 1px 分隔 |

旧的 `--sky-*` / `--gold-*` / `--accent` 等令牌已全部别名到新体系，样式表里不再出现蓝色。

**动效**（第 20 节，纯 CSS，零依赖）：

- 场景切换：`.vn-stage.is-scene-change` → 背景 `vn-bg-in`（推近淡入 760ms）+ 立绘 `vn-sprite-in`（左侧滑入 520ms）；
  只在场景指纹变化的那一帧挂类，普通操作不重放；
- 选项：`vn-fade-up` 错峰入场（`--i` × 45ms），悬停整块变红 + 高光扫过；
- 弹窗/事件/结局：`vn-zoom-in` / `vn-fade-up` 入场；
- 抽屉：`vn-slide-in-right`；
- 动效关闭：`html.reduce-motion` 与 `prefers-reduced-motion` 双保险，全部 animation 关闭（选项卡填充例外，见 DESIGN.md）。

### 季节配色（游戏内）

标题页 / 创建角色保持红白黑；进入游戏后 `#app[data-season]` 由 `state.turn` 决定：

| 回合（学年内） | 1–3 | 4–6 | 7–9 | 10 |
|---|---|---|---|---|
| 季节 | 秋 | 冬 | 春 | 夏 |
| 主题键 | `autumn` | `winter` | `spring` | `summer` |

强调色、浅色阶、纸色一起换，选项/菜单/弹窗/名牌/进度条自动跟随；
换季有 320ms 的颜色过渡。色值见 [`DESIGN.md`](DESIGN.md) 第 10 节。
