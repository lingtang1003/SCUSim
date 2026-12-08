# A 分工详细设计说明书（核心引擎与集成）

本目录是成员 A（张婧钰）负责的《系统详细设计说明书》交付物，对应概要设计 V1.4 中的 **CSCI-1 主干**（rng / state / engine / ending / relation / storyline）、**CSCI-6 启动协调**（main.js）以及**整体集成**。

## 交付物

| 文件 | 说明 |
|---|---|
| `核心引擎与集成-张婧钰.docx` | 正文（48 页，含 10 张图、20 张表） |
| `核心引擎与集成-张婧钰.pdf` | 同内容 PDF，便于预览与打印 |
| `figs/` | 正文插图的 PNG 源文件（fig3-1 ~ fig4-2） |

## 文档结构

- 第 1 章 范围：CSCI 划分、A 的功能域、CSCI 层次
- 第 2 章 引用的文档
- 第 3 章 CSCI 详细设计：模块结构（图 3-1）、接口关系（图 3-2）、启动 / 回合推进 / 事件派发 / 选项结算 / 弹窗队列 / 结局判定的运行组织（图 3-3 ~ 图 3-8）、性能与约束、整体集成门禁
- 第 4 章 类详细设计：RandomService、GameStateRecord、TurnEngine、EndingJudge、Relation（图 4-1）、Storyline（图 4-2）、AppCoordinator
- 第 5 章 数据说明；第 6 章 需求可追踪性；附录 A~D

## 重新生成

```bash
python tools/make_figs_a.py     # 生成 fig3-1 ~ fig3-3
python tools/make_figs_a2.py    # 生成 fig3-4 ~ fig4-2
python tools/make_doc_a.py      # 生成 docx（依赖 python-docx 与 PIL）
```

图与文均从当前仓库代码（`src/core/*.js`、`src/main.js`）与配置（`config/*.json`）推导，改动代码后重跑上述脚本即可同步。

## 相关验证

```bash
node tests/unit/a-engine.mjs              # 83 项：引擎规则
node tests/unit/a-main.mjs                # 15 项：协调层与弹窗队列
node tests/unit/a-relation-storyline.mjs  # 32 项：好感与剧情线
node tests/unit/a-browser-e2e.mjs         # 26 项：真实浏览器主流程
```
