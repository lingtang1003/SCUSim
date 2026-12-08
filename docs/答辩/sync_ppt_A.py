# -*- coding: utf-8 -*-
"""同步 PPT 到 SRS v3 / 概要设计：第一批（全局替换 + P03/P06/P07/P10/P13/P14）。"""
import sys
from pptx import Presentation

sys.path.insert(0, r"D:\My_projects\SCUSim\docs\答辩")
from _pptlib import (RED, RED_SOFT, INK, INK2, INK3, PAPER, CARD, BORDER, GOLD,
                     text, rect, add_table, replace_in_slide, clear_content, set_tf, backup)

TARGET = r"D:\My_projects\SCUSim\docs\答辩\SCUSim_小组汇报_v2.pptx"
BAK = r"D:\My_projects\SCUSim\docs\答辩\_v2_backup_before_sync.pptx"

GLOBAL_PAIRS = [
    ("439 条自动化断言", "413 条自动化断言（17 套件）"),
    ("439 条断言全绿", "413 条断言全绿"),
    ("439 条断言", "413 条断言"),
    ("439", "413"),
    ("17 套回归 + 5 套单测", "17 套回归（413 断言）+ 5 套单测"),
    ("10 份配置", "11 张配置表"),
    ("config/*.json（10 份 · 13,593 行）", "config/*.json（11 张 · 13,593 行）"),
    ("config/*.json（10 份）", "config/*.json（11 张）"),
    ("JSON 配置 10 份", "JSON 配置 11 张"),
    ("六层 CSCI", "七层 CSCI"),
    ("六层选型", "七层选型"),
    ("好感 5 档", "好感 4 阶段"),
    ("6 个 CSCI", "7 个 CSCI"),
    ("Node.js 24", "Node.js ≥ 16"),
    ("localStorage/IndexedDB", "IndexedDB（降级 LocalStorage）"),
    ("localStorage + 版本校验", "IndexedDB + 版本校验"),
    ("17 个地点（江安 + 望江）", "17 个地点（江安 12 + 望江 5）"),
    ("19 种结局", "19 个结局（12 角色 + 7 属性）"),
    ("18 条功能需求（RTM-1.1.0 ~ RTM-6.2.0）全部落地",
     "需求文档 SCUSim-JS-0001：9 部分功能、28 个用例（SCUSim-SRS-1.1.0 ~ 9.3.0）全部落地"),
    ("玩家能做的 7 类操作", "需求文档的 9 部分功能"),
    ("10 份配置加载", "11 张配置加载"),
    ("13,593 行内容", "13,593 行配置"),
    ("（10 份）", "（11 张）"),
    ("10 份", "11 张"),
]


def main():
    backup(TARGET, BAK)
    prs = Presentation(TARGET)
    log = []
    for s in prs.slides:
        replace_in_slide(s, GLOBAL_PAIRS, log)
    print('global replacements:', len(log))

    # ---------------- P03 项目速览 ----------------
    s = prs.slides[2]
    vals = [("40", "回合 / 一局", "8 学期 × 5 回合"),
            ("4", "行动点 / 每回合", "7 类行动 · 界面动作"),
            ("17", "地点", "江安 12 + 望江 5 · 双地图"),
            ("241", "事件", "固定 4 + 随机 237（156 + 81）"),
            ("19", "结局", "12 角色线 + 7 属性"),
            ("413", "自动化断言", "17 套回归 + 5 套单测")]
    targets = [(9, 10, 11), (13, 14, 15), (17, 18, 19), (21, 22, 23), (25, 26, 27), (29, 30, 31)]
    for (vi, li, si), (v, l, sub) in zip(targets, vals):
        set_tf(s.shapes[vi].text_frame, v)
        set_tf(s.shapes[li].text_frame, l)
        set_tf(s.shapes[si].text_frame, sub)
    set_tf(s.shapes[32].text_frame,
           '形态：纯静态单页应用（无后端、无账号、无构建），7 个 CSCI 全部运行在浏览器页面进程内。')
    set_tf(s.shapes[33].text_frame,
           '技术底座：原生 ES Modules + 原生 CSS + IndexedDB（降级 LocalStorage）+ mulberry32 确定性随机。')

    # ---------------- P06 功能需求（9 部分 28 用例） ----------------
    s = prs.slides[5]
    set_tf(s.shapes[3].text_frame, '功能性需求：9 部分功能、28 个用例')
    set_tf(s.shapes[4].text_frame,
           '需求文档 SCUSim-JS-0001 §3.1：SCUSim-SRS-1.1.0 ~ 9.3.0，共 28 个底层用例，全部落地')
    clear_content(s)
    rows = [
        ['#', '功能（SRS 编号）', '玩家可以做什么', '实现要点'],
        ['1', '角色创建管理\n1.1 ~ 1.5', '姓名 / 性别 / 8 学院 / 20 点属性 / 3 标签 / 9 张立绘', '六步向导；标签属性修正叠加 + 事件权重'],
        ['2', '回合与行动\n2.1 ~ 2.2', '40 回合、每回合 4 个行动点、7 类行动（含吃饭）', '低健康限制行动；AP 耗尽自动推进'],
        ['3', '经济系统\n3.1 ~ 3.3', '每周 −15、每 4 周 +80；金钱为负只能兼职', 'economy 结算 + 负债事件置入队列'],
        ['4', '学业系统\n4.1 ~ 4.6', '8 次期末考、课程表取科目、绩点、挂科警告', '公共课 + 学院专业课；大四只考公共课'],
        ['5', '事件系统\n5.1 ~ 5.3', '241 条事件（固定 4 + 随机 237），选项带前置', '权重 × 标签 × 学院；前置不满足置灰'],
        ['6', '结局系统\n6.1 ~ 6.2', '19 个结局（12 角色 + 7 属性），图鉴跨周目', '按 priority 取最高；gallery 永久保留'],
        ['7', '地图与地点\n7.1 ~ 7.2', '江安 12 + 望江 5 共 17 个地点，换地点不耗 AP', '地点限制可用行动；活动点按健康门槛'],
        ['8', '关系与剧情线\n8.1 ~ 8.2', '6 名角色、12 条剧情线、好感 0–100 四阶段', '窗口内推进；错过即断线，一局一条主线'],
        ['9', '音频与系统设置\n9.1 ~ 9.3', '8 首 BGM（四季）、5 个音效、音量 0–100、存档位与回放', '缺失静默降级；自动播放被拦截时等待交互'],
    ]
    add_table(s, 0.85, 1.68, 12.0, rows, [0.5, 2.5, 5.0, 4.0], size=11.2, head=11.8, row_h=0.40, max_h=4.95)

    # ---------------- P07 规模与约束 ----------------
    s = prs.slides[6]
    set_tf(s.shapes[3].text_frame, '需求规模与四条架构约束')
    set_tf(s.shapes[4].text_frame, '规模决定“内容要外置”，约束决定“架构不能花哨”')
    knobs = [(8, '12', '性格标签'), (10, '7', '行动'), (12, '17', '地点（12+5）'),
             (14, '241', '事件'), (16, '19', '结局（12+7）'), (18, '212', '课程')]
    for idx, v, l in knobs:
        set_tf(s.shapes[idx].text_frame, v)
        set_tf(s.shapes[idx + 1].text_frame, l)
    set_tf(s.shapes[20].text_frame,
           '内容量全部写在 11 张 JSON 配置表里（13,593 行，7 张必修 + 4 张可选），代码只负责规则 —— 这是它能继续长大的前提。')
    rules = [
        (22, 23, '① 依赖方向单向', '表现 → 协调 → 核心 / 事件 → 配置、存储；禁止逆向与循环依赖'),
        (25, 26, '② 核心层不碰宿主 API', 'core / events 禁止引用 DOM、LocalStorage、IndexedDB'),
        (28, 29, '③ 随机数唯一入口', 'mulberry32（rng.js），核心逻辑禁 Math.random，同种子可复现'),
        (31, 32, '④ 数值全部外置', '11 张配置表承载全部数值与内容，代码不硬编码数值'),
    ]
    for ti, si, t, sub in rules:
        set_tf(s.shapes[ti].text_frame, t)
        set_tf(s.shapes[si].text_frame, sub)

    # ---------------- P10 技术栈总览 ----------------
    s = prs.slides[9]
    set_tf(s.shapes[3].text_frame, '技术栈总览：七层选型与理由')
    clear_content(s)
    rows = [
        ['层 / CSCI', '选型', '为什么'],
        ['表现层（CSCI-5）', '原生 ES2020 Modules + 原生 CSS（无框架、无构建）', '改完刷新即生效；静态托管零配置'],
        ['协调层（CSCI-6）', 'main.js 单入口：启动引导、弹窗队列、落盘调度', '唯一同时接触 engine / storage / ui 的编排层'],
        ['核心 / 事件（CSCI-1/2）', '纯函数模块 + 单一 GameState（显式传参）', '可序列化即存档；Node 可直接断言'],
        ['配置层（CSCI-3）', '11 张 JSON + 两级校验 + 9 张索引 Map', '内容与代码分离；致命问题启动即报错'],
        ['存储层（CSCI-4）', 'IndexedDB（主）+ LocalStorage 降级 + .scusim', '无后端也能存档、导出、跨机迁移'],
        ['音频层（CSCI-7）', '原生 <audio>：BGM 8 首 + 音效 5 个', '仅加载当前曲目；缺失静默降级'],
        ['随机 / 工程', 'mulberry32 · Node http（5173）· 17 套件 413 断言', '零依赖；同种子可复现；PR 预览'],
    ]
    add_table(s, 0.85, 1.68, 12.0, rows, [2.4, 5.6, 4.0], size=11.6, head=12, row_h=0.46, max_h=4.20)
    text(s, 0.85, 6.06, 12.0, 0.30, '为什么不用 React / Vue / Vite？', size=14, bold=True, color=RED)
    text(s, 0.85, 6.40, 12.0, 0.56,
         '① 课程硬约束：零运行时依赖、Cloudflare Pages 选 None 预设；② 演示风险：构建失败会在现场变成事故；'
         '③ 学习目标：亲手写状态机 + 渲染。', size=11.5, color=INK2, line=1.25)

    # ---------------- P13 测试工具链 ----------------
    s = prs.slides[12]
    set_tf(s.shapes[19].text_frame, 'Node 内置 http 静态服务（server.js，127.0.0.1:5173）')
    set_tf(s.shapes[26].text_frame,
           '→ 413 条断言里约 1/3 是这类界面断言：结构、类名、文案、开关状态，都能在没有浏览器的情况下被守住。')

    # ---------------- P14 模块划分（7 个 CSCI） ----------------
    s = prs.slides[13]
    set_tf(s.shapes[3].text_frame, '模块划分：7 个 CSCI 与负责人')
    clear_content(s)
    rows = [
        ['CSCI', '模块（代码位置）', '负责人', '关键职责'],
        ['CSCI-1', 'GameCore：core/{rng,state,engine,economy,academy,ending,rhythm,relation,storyline}',
         '张婧钰', '回合行动、收支负债、考试绩点、结局判定、状态与随机数、关系与剧情线、每周规则'],
        ['CSCI-2', 'EventSystem：events/eventManager.js', '王伊童', '权重计算、随机抽取、选项可用性与后果结算、剧情分片合并'],
        ['CSCI-3', 'ConfigLoader：config/{loader,schema}.js + config/*.json', '刘亦含', '11 张表加载、两级校验、9 张索引表构建'],
        ['CSCI-4', 'StorageService：storage/storage.js', '张婧钰', 'IndexedDB 存档 + 6 手动位、降级、图鉴设置、.scusim'],
        ['CSCI-5', 'UIPresentation：ui/ui.js + css/ + assets/', '黎筱钰', '地图、立绘、对话框、选项、弹窗、关系面板、结局图鉴'],
        ['CSCI-6', 'AppCoordinator：main.js', '张婧钰', '启动引导、弹窗队列、落盘调度、音频切换调度'],
        ['CSCI-7', 'AudioService：audio/audio.js + assets/audio/', '黎筱钰', 'BGM 8 首 + 音效 5 个、音量控制、缺失降级'],
    ]
    add_table(s, 0.85, 1.64, 12.0, rows, [1.15, 5.0, 1.15, 4.7], size=10.6, head=11.4, row_h=0.40, max_h=4.45)
    text(s, 0.85, 6.24, 12.0, 0.30,
         '依赖方向：CSCI-5 → CSCI-6 → CSCI-1／CSCI-2 → CSCI-3、CSCI-4（严禁逆向与循环）；CSCI-7 由 CSCI-6 调度。',
         size=11, color=INK3)

    prs.save(TARGET)
    print('saved A')


if __name__ == '__main__':
    main()
