---
name: p3-remaining-tasks
description: P3 数据观测台剩余待开发任务清单
metadata:
  type: project
---

## P3 数据观测台 — 未完成任务

### 已完成骨架
- AuditTable.tsx — 普通列表 & 静态样式
- BentoBox dark/light 双拼布局
- 宪法 2.3 异常行 CSS 类已定义

### 待开发（按优先级）
1. **虚拟滚动** — react-window FixedSizeList 替换普通列表（2000行<100ms）
2. **列 Stretch** — 首列 flex-1 自适应，125%缩放无截断
3. **AuditRow 独立组件** — 从 AuditTable 抽出，加三态视觉（normal/anomaly/resolved）
4. **键盘导航** — useKeyboardNavigation hook（Tab/Enter/递进）
5. **Enter 核销** — useAnomalySubmit hook + PUT /audit/records/{id}
6. **后端字段级更新** — PUT 端点 + JSON Path 解析 + dept 权限过滤
7. **暗黑沉浸细节** — 表头固定阴影、悬停态、滚动条

### 依赖
- P0/P1/P2 全部完成，可直接开工
- 前端服务：localhost:5173
- 后端服务：localhost:8000

### 宪法审查要点
- grep 'font-weight:5\|font-weight:7\|font-weight:bold\|font-bold' → 0
- Tab+Enter 全程无需鼠标
