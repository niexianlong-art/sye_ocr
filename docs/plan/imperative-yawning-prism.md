# SYE_OCR 智能视觉数据吞吐与交叉审计系统 — 实施计划

## Context

**业务目标**：构建企业级非结构化数据吞吐网关，解决车间手写单据录入滞后（>24h）和财务审计人工疲劳漏检两大核心痛点。系统通过 PaddleOCR + LLM 双擎驱动，将单据图片 100% 转化为结构化 JSON 数据注入 MES/ERP 管线。

**驱动文档**：
- `智能视觉数据吞吐与交叉审计系统PRD.md` — 产品需求与架构
- `CLAUDE.md` — AI 代码生成宪法（Apple HIG 约束、安全规约、性能 NFR）

**项目状态**：Greenfield 工程，零代码起步。当前仅存上述两篇文档。

---

## 技术选型总览

| 层 | 选型 | 宪法约束 |
|---|---|---|
| **前端框架** | React 18 + TypeScript | — |
| **虚拟滚动** | react-window | 4.1 首屏 < 100ms |
| **CSS** | Tailwind CSS（剪枝版） | 2.1 禁 500/700/bold; 2.2 用 pt 禁 px |
| **后端框架** | FastAPI (async) | — |
| **ORM** | SQLAlchemy 2.0 async | 3.1 混合存储 |
| **任务队列** | Celery + Redis | 4.1 异步处理 |
| **OCR** | PaddleOCR（V1.0 原生引擎，V1.1 ONNX INT8） | — |
| **本地 LLM** | Qwen-2.5-14B-Instruct-INT4 (vLLM/Ollama) | 3.3 Outlines 强锁 |
| **云端 LLM** | 公有云 API（阿里/百度千帆） | 5.2 脱敏→发送→回填 |
| **数据库** | MySQL 8.0 + SQLite 冷备 | 4.4 断网自愈 |
| **文件** | 本地存储（V1.0）/ MinIO（V1.1） | — |

---

## 项目目录结构

```
SYE_OCR/
├── frontend/                          # React + TypeScript
│   ├── src/
│   │   ├── components/                # 通用组件
│   │   │   ├── ui/                    # PillButton, BentoBox, StatusBadge...
│   │   │   ├── DataObservatory/       # 左侧观测台 (AuditTable, AuditRow)
│   │   │   └── AIChatPanel/           # 右侧智能助理 (UserBubble, AICard)
│   │   ├── hooks/                     # useChunkedUpload, useWebSocket, useVirtualScroll
│   │   ├── stores/                    # Zustand 状态管理
│   │   └── styles/                    # tailwind.config, index.css (宪法约束入口)
│   └── package.json
│
├── backend/
│   ├── app/
│   │   ├── api/                       # FastAPI 路由
│   │   │   ├── upload.py              # 流式切片上传
│   │   │   ├── audit.py               # 审计记录 CRUD
│   │   │   ├── templates.py           # 模板管理
│   │   │   └── ws.py                  # WebSocket
│   │   ├── core/                      # 配置、中间件
│   │   │   ├── config.py
│   │   │   ├── dept_filter.py         # X-Department-Key 拦截（宪法 3.2）
│   │   │   └── desensitize.py         # 脱敏/回填（宪法 5.2）
│   │   ├── models/                    # SQLAlchemy ORM
│   │   │   ├── audit_record.py        # smart_audit_records 混合存储
│   │   │   └── template_cache.py      # vendor_layout_templates
│   │   ├── services/
│   │   │   ├── ocr/                   # PaddleOCR 引擎
│   │   │   ├── llm/                   # LLM 管道 + Outlines Schema
│   │   │   └── audit/                 # 三单互锁引擎
│   │   ├── tasks/                     # Celery 任务
│   │   │   ├── ocr_task.py
│   │   │   └── llm_task.py
│   │   ├── gateway/                   # 双擎路由
│   │   │   ├── router.py              # 动态路由（宪法 4.3）
│   │   │   └── cloud_engine.py        # Mode B
│   │   └── db/
│   │       ├── session.py
│   │       └── offline.py             # SQLite 冷备（宪法 4.4）
│   ├── alembic/
│   └── requirements.txt
│
├── docker/                            # Docker 编排
├── data/                              # 运行时数据（图片、模板缓存）
├── CLAUDE.md                          # 开发宪法
└── PRD.md                             # 需求文档
```

---

## P3：左侧数据观测台 — 详细任务拆解（6天）

### 任务 3.1：重构 AuditTable 为虚拟滚动（Day 1）

**目标**：将当前 `AuditTable.tsx` 的普通列表改为 `react-window` 的 `FixedSizeList`，2000 行首屏渲染 < 100ms（宪法 4.1）

- [ ] 安装 `@types/react-window`（已加，确认）
- [ ] 在 `frontend/src/components/DataObservatory/AuditTable.tsx` 中：
  - 引入 `react-window` 的 `FixedSizeList`
  - 定义行高常量 `ROW_HEIGHT = 48`（px，首行表头 40px）
  - 将 `AuditRow` 独立为 `AuditRow({ index, style, data })` 组件，接收 `style` 参数（虚拟滚动必需）
  - `FixedSizeList` 绑定 `height={容器高度}`、`width`、`itemCount={records.length}`、`itemSize={ROW_HEIGHT}`
  - 外层容器使用 `ResizeObserver` 或 `useRef` + `clientHeight` 动态传递高度
- [ ] 宪法审查：虚拟滚动后 `td` 计数 = 可视行数 × 5，非 `length × 5`

**产出文件**：`src/components/DataObservatory/AuditTable.tsx`（重写）
**验收标准**：Chrome Performance 面板，2000 条渲染 < 100ms，滚动流畅 55fps+

---

### 任务 3.2：列 Stretch 自伸缩 + 防截断（Day 1）

**目标**：表格列宽自动撑开，125%/150% 缩放下首列无 `...` 截断（宪法 2.2）

- [ ] 表头 flex 布局改为 `flex-1 min-w-0` + 特定列 `w-28` / `w-40` 固定占比
- [ ] 首列（`associated_no` / `record_id`）不加 `max-width`，用 `flex-1 min-w-[140px]` 自动撑开
- [ ] `index.css` 已声明 `.data-table-cell`（宪法 2.2），确认在所有数据 `<span>` 上应用：
  ```css
  overflow: visible !important;
  text-overflow: clip !important;
  white-space: normal !important;
  ```
- [ ] 125% 缩放手动检查：窗口缩放到 125%，确认无截断

**产出文件**：`AuditTable.tsx` + `index.css`（已有，验证即可）
**验收标准**：125% 缩放下，首列完整显示 "SD-20260615-00342" 不被 `...` 截断

---

### 任务 3.3：异常行视觉体系（Day 2）

**目标**：宪法 §2.3 微光红/微光绿 + 3px 苹果色左边缘阻断条

- [ ] 在 `AuditRow.tsx` 中，新增 `AuditRow` 独立文件（从 `AuditTable.tsx` 抽出）
- [ ] 状态机三态视觉：

| 状态 | 衬底 | 左边缘 |
|------|------|--------|
| normal | 无 | `3px solid transparent` |
| anomaly | `rgba(255,69,58,0.02)` | `3px solid #FF453A` |
| resolved | `rgba(48,209,88,0.01)` | `3px solid #30D158` |

- [ ] 使用 Framer Motion `layout` 动画实现异常行→自愈态的平滑过渡
- [ ] 异常行金额文字色为 `text-[#FF453A]/80`

**产出文件**：`src/components/DataObservatory/AuditRow.tsx`（新建）
**验收标准**：异常行微光红 + 红色左边缘；修复后平滑过渡到微光绿

---

### 任务 3.4：纯键盘流盲操（Day 3-4）

**目标**：Tab 导航 + Enter 核销 + 自动褪色下移 + 焦点滚屏（宪法 2.4）

- [ ] 创建 `src/hooks/useKeyboardNavigation.ts`：
  - 全局 `keydown` 监听
  - 维护 `focusIndex`（当前聚焦行序号）
  - `Tab` 键：`focusIndex++` 循环，`event.preventDefault()` 阻止浏览器默认 Tab
  - `Enter` 键：触发 `handleSubmit(focusIndex)`
- [ ] 创建 `src/hooks/useAnomalySubmit.ts`：
  - `handleSubmit(recordId)`：
    1. 读取该行编辑态的字段值
    2. `PUT /api/v1/audit/records/{id}` 发送更新
    3. 成功 → 该行 `is_anomaly = false`（触发 Framer Motion 褪色）
    4. `focusIndex++` 自动下移
    5. `el.scrollIntoView({ behavior: 'smooth', block: 'center' })` 滚屏聚焦
- [ ] 在 `AuditRow.tsx` 中：
  - 异常行金额单元格设为 `contentEditable` + `tabIndex={0}`
  - 激活编辑态时添加 `outline: 2px solid #0071E3` 聚焦环（宪法 2.4 focus-visible）
- [ ] 宪法审查：鼠标全程不碰，仅 Tab + Enter 完成修改→提交→下移→滚屏全流程

**产出文件**：
- `src/hooks/useKeyboardNavigation.ts`（新建）
- `src/hooks/useAnomalySubmit.ts`（新建）
- `src/components/DataObservatory/AuditRow.tsx`（更新编辑态）
**验收标准**：Tab 在行间循环聚焦，Enter 提交后微光红→灰禁用态，焦点自动下移并滚屏

---

### 任务 3.5：后端 PUT /audit/records/{id} 完整实现（Day 4）

**目标**：支持宪法 2.4 的 Enter 键字段级核销

- [ ] 在 `backend/app/api/audit.py` 中实现 `PUT /api/v1/audit/records/{id}`：
  ```python
  @router.put("/audit/records/{record_id}", response_model=AuditRecordUpdateResponse)
  async def update_record(record_id: int, body: AuditRecordUpdateRequest):
      # 1. 解析 field (JSON Path 如 "llm_payload.items[0].amount")
      # 2. 校验部门权限 (宪法 3.2 X-Department-Key)
      # 3. 更新字段
      # 4. 重置 is_anomaly = 0
      # 5. 返回新状态
  ```
- [ ] JSON Path 解析工具（支持 `items[0].amount` 语法）
- [ ] 权限硬拦截：`X-Department-Key` 请求头 + ORM `filter(Record.dept_id == dept_id)`（宪法 3.2）

**产出文件**：`backend/app/api/audit.py`（重写）、`backend/app/core/dept_filter.py`（新建）
**验收标准**：`PUT /audit/records/20000` 更新金额 → 返回 `is_anomaly: false`

---

### 任务 3.6：PURE_MOCK 模式下全流程验证（Day 5）

**目标**：打通 "点模拟上传 → 虚拟滚动渲染 → Tab 导航 → Enter 核销 → 褪色下移" 全链路

- [ ] 前端 `AuditTable`：PURE_MOCK 数据直接渲染虚拟滚动，不依赖后端
- [ ] 键盘导航：PURE_MOCK 模式下也可 Tab+Enter（本地状态变更，不调 API）
- [ ] 视觉验收：对照宪法 §2.1-2.4 逐条审查

**验收标准**：全键盘走通"模拟上传 → 浏览2000行 → 编辑异常行 → Enter提交 → 下移"

---

### 任务 3.7：暗黑主题沉浸式微调（Day 5-6）

**目标**：打磨 macOS Pro 级暗黑数据观测台视觉细节

- [ ] 表头固定 + 滚动时阴影
- [ ] 行悬停态微亮 `hover:bg-white/[0.02]`
- [ ] 滚动条暗黑风格（`index.css` 已有，确认生效）
- [ ] 药丸按钮在暗黑背景下的对比度（`#0071E3` on `#1C1C1E`）

**产出文件**：`AuditTable.tsx`、`index.css`
**验收标准**：UI 截图对比 PRD 第四章规格一致

---

### P3 宪法审计清单（Day 6 终验）

| 条款 | 检查项 | 方法 |
|------|--------|------|
| §2.1 | 表头 `font-weight:600`，数据 `font-weight:400`，零 `500/700/bold` | `grep -r "font-weight:5\|font-weight:7\|font-weight:bold\|font-bold" frontend/src/` → 0 |
| §2.2 | 字号 `pt`，无 `px`；Stretch 首列不固定宽 | `grep "\\dpx" frontend/src/` → 0；125% 缩放目检 |
| §2.3 | 异常行微光红 + 3px `#FF453A`；自愈微光绿 + 3px `#30D158`；按钮 `#0071E3` 药丸 | 视觉 + 代码 |
| §2.4 | Tab 导航 + Enter 提交 + 褪色下移 + 滚屏聚焦 | 功能测试全程无鼠标 |
| §4.1 | 虚拟滚动 2000 行 < 100ms | Chrome Performance 录制 |

### P0：基础设施（3天）

**关键交付**：
- ✅ React + FastAPI 脚手架搭建
- ✅ Tailwind CSS 宪法剪枝版（tailwind.config.ts 强锁 `fontWeight: [400, 600]`、`pt` 字号、Apple 色板）
- ✅ `smart_audit_records` 建表（物理列 + llm_payload JSON）
- ✅ Celery + Redis 集成
- ✅ Docker Compose 全栈编排

**宪法审查点**：tailwind.config.ts 零 `font-weight:500/700/bold`、零 `px` 字号

### P1：上传 + OCR 核心流水线（5天）

**关键交付**：
- ✅ 前端拖拽上传 + `useChunkedUpload`（20张/批滑动窗口）
- ✅ FastAPI 上传 API（init → chunk → complete） + 图片落盘
- ✅ PaddleOCR 引擎封装（拉直去噪 → OCR 识别 → raw_ocr_text 入库）
- ✅ 印章/批注检测

**API**：`POST /upload/init` → `POST /upload/chunk` → `POST /upload/complete` → `GET /batch/{id}/status`

**宪法审查点**：上传内存峰值 < 500MB（4.1 切片约束）

### P2：LLM 结构化管道（6天，依赖 P1）

**关键交付**：
- ✅ Qwen-2.5-14B-Instruct-INT4 本地部署（vLLM）
- ✅ Outlines JSON Schema 定义（财务 + 车间双 Schema）
- ✅ Token 级 Schema 掩码拦截 → llm_payload 写入
- ✅ 手写纠错（SKU-4O4O-TH → SKU-4040-TH）

**宪法审查点**：连续 100 次调用零 JSON 解析错误（3.3 强锁）

### P3：左侧数据观测台（6天，与 P2 可并行）

**关键交付**：
- ✅ `AuditTable` 组件（react-window 虚拟滚动，2000 行 < 100ms）
- ✅ 列头 `font-weight: 600` + Stretch 自伸缩（防 `...` 截断）
- ✅ 异常行微光红 `rgba(255,69,58,0.02)` + 3px `#FF453A` 左边缘阻断条
- ✅ Tab 导航 + Enter 核销 + 褪色下滚
- ✅ 药丸按钮 `#0071E3`

**宪法审查点**：虚拟滚动 < 100ms / 125% 缩放下无截断 / 纯键盘全流程

### P4：版式模板缓存（4天，与 P3 并行）

**关键交付**：
- ✅ `vendor_layout_templates` 缓存表
- ✅ 特征哈希（SHA-256 表头+坐标+金额位）
- ✅ 命中→局部切片→轻量 LLM（≤ 1.5s/张）
- ✅ "设为模板" 按钮

**宪法审查点**：命中缓存 ≤ 1.5s SLA（4.2）

### P5：智能助理 + 双擎路由 + 脱敏（8天，关键路径）

**关键交付**：
- ✅ WebSocket 实时通信（推理流式推送）
- ✅ 右侧桃橘气泡 `#FFEDD5` + `#9A3412` + AI 纯白卡片
- ✅ 推理风琴窗（默认收起，低饱和灰）
- ✅ 局部高亮图片联动（悬停行→显示对应 OCR 区域放大图）
- ✅ 双擎路由网关（本地队列 > 200 自动切 Mode B）
- ✅ 脱敏→发送→回填（银行账号/手机号/供应商名）

**API**：`WS /ws/assistant`

**宪法审查点**：气泡桃橘色 / 脱敏占位符可回填 / 队列溢出自动切换

### P6：交叉审计三单互锁（5天）

**关键交付**：
- ✅ ThreeWayMatcher 引擎（发票-送货单-入库单）
- ✅ 金额比对 + 有票无货检测
- ✅ 控制流信号 (WS → AuditTable 异常行亮起)

**宪法审查点**：控制流 < 1s 到前端 / FIN 不可读 WS 记录（3.2）

### P7：性能调优 + 断网自愈（5天）

**关键交付**：
- ✅ 2000 张压测（4 Worker ≤ 20min 全部完成）
- ✅ 断网检测 → SQLite 冷备 → 网络恢复 → 自动断点续传
- ✅ 虚拟滚动 55fps+ 确认
- ✅ 全链路宪法审计（grep `font-weight:5\|700\|bold\|font-bold` 等）

**宪法审查点**：4 Worker/2000张/20min / 断网不丢数据

---

## 关键 API 路由总表

| 方法 | 路径 | 阶段 | 说明 |
|------|------|------|------|
| GET | `/api/v1/health` | P0 | 健康检查 |
| POST | `/api/v1/upload/init` | P1 | 初始化批次 |
| POST | `/api/v1/upload/chunk` | P1 | 上传分片（20张） |
| POST | `/api/v1/upload/complete` | P1 | 完成批次 |
| GET | `/api/v1/upload/batch/{id}/status` | P1 | 批次进度 |
| GET/PUT | `/api/v1/audit/records[/{id}]` | P3 | 审计记录 |
| GET | `/api/v1/audit/records/{id}/image` | P5 | 原始图片 |
| GET | `/api/v1/audit/records/{id}/image/region` | P5 | 局部切片 |
| POST | `/api/v1/templates` | P4 | 设为模板 |
| WS | `/api/v1/ws/assistant` | P5 | 智能助理 WebSocket |

---

## 宪法约束审查清单（代码生成后逐项确认）

| 条款 | 约束 | 验证方式 |
|------|------|----------|
| 2.1 | 禁 500/700/bold，表头用 600，正文用 400 | `grep` + 视觉检查 |
| 2.2 | 字号用 `pt`、禁用 `px`；Bento Box 大留白；Stretch 防截断 | `grep "\\dpx"` + 125%缩放 |
| 2.3 | 异常行 `rgba(255,69,58,0.02)` + `3px #FF453A`；气泡 `#FFEDD5`+`#9A3412`；按钮 `#0071E3` | 视觉 + 代码 |
| 2.4 | Tab 导航 + Enter 核销 + 自动下移 | 功能测试 |
| 3.1 | `smart_audit_records` 物理列 + JSON 混合 | Schema 审查 |
| 3.2 | `X-Department-Key` 拦截 + ORM `filter(dept_id ==)` | 代码 + 功能测试 |
| 3.3 | Outlines/Jsonformer Token 级 Schema 拦截 | 100 次零错误 |
| 4.1 | 20 张/批切片；虚拟滚动 < 100ms | 内存 + 性能检测 |
| 4.2 | 特征哈希命中→≤ 1.5s/张 | 日志 + 计时 |
| 4.3 | 队列 > 200 自动溢出 Mode B；脱敏→发送→回填 | 模拟测试 |
| 4.4 | 断网→SQLite→续传 | 网络拔插测试 |

---

## 最优并行策略

```
Week 1:     P0
Week 2-3:   P1 ─────────────────
Week 3-4:         P2 (LLM)    P3 (观测台)    P4 (模板)
Week 5-6:               P5 (助理+路由+脱敏)
Week 6:                     P6 (审计引擎)
Week 7:                           P7 (压测+断网)
```

---

## 验证方法

1. **P0-P4 每阶段**：`docker-compose up` → 调用 health API → 运行该阶段功能测试
2. **P1 端到端**：上传 5 张测试图 → 检查 `raw_ocr_text` 入库 + 进度条正确
3. **P7 压测**：Python 脚本 `POST 2000 张` → 计时 ≤20min → 检查无 OOM
4. **宪法合规**：每个 PR 自动 `grep font-weight:5` / `font-weight:7` / `font-weight:bold` / `font-bold` → 零命中
