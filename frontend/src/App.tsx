/**
 * SYE_OCR 主应用布局
 *
 * 宪法 §4.3: Bento Box 双拼空间
 *   - 上方: Apple Light 灰白交互触发区
 *   - 下方: macOS Dark 沉浸式数据观测台
 */
import DebugLevelSwitch from './components/NavBar/DebugLevelSwitch';
import DropZone from './components/UploadZone/DropZone';
import UploadProgress from './components/UploadZone/UploadProgress';
import AuditTable from './components/DataObservatory/AuditTable';
import StatusBar from './components/StatusBar';

export default function App() {
  return (
    <div className="h-screen flex flex-col bg-black text-white font-normal text-13pt">
      {/* ═══════ 宪法 §4.3: 上方交互触发区 — Apple Light ═══════ */}
      <header className="flex flex-col px-bento-lg py-4 bg-[#FBFBFD] border-b border-[#E5E5EA]">
        {/* 顶层: 标题 + 调试开关 */}
        <div className="flex items-start justify-between mb-3">
          <div>
            <h1 className="text-20pt font-semibold text-[#1C1C1E] tracking-tight">
              SYE_OCR
            </h1>
            <p className="text-10.5pt font-normal text-[#8E8E93] mt-0.5">
              智能视觉数据吞吐与交叉审计系统
            </p>
          </div>
          <DebugLevelSwitch />
        </div>

        {/* 第二层: 操作栏 */}
        <DropZone />
        <UploadProgress />
      </header>

      {/* ═══════ 宪法 §4.3: 下方数据观测台 — macOS Dark ═══════ */}
      <main className="flex-1 flex gap-bento p-bento bg-black overflow-hidden">
        {/* 左侧: 数据观测台 */}
        <div className="flex-1 flex flex-col rounded-bento-card bg-[#1C1C1E] overflow-hidden">
          {/* 观测台标题 */}
          <div className="flex items-center justify-between px-4 pt-3 pb-2">
            <h2 className="text-13pt font-semibold text-white/80">
              数据观测台
            </h2>
            <span className="text-9pt font-normal text-white/30">
              Stretch 自伸缩 · 宪法 §2.2
            </span>
          </div>
          <div className="flex-1 overflow-auto">
            <AuditTable />
          </div>
        </div>

        {/* 右侧: 智能助理占位 (P5 实现) */}
        <div className="w-80 flex flex-col rounded-bento-card bg-black border border-[#38383A]">
          <div className="flex items-center justify-between px-4 pt-3 pb-2">
            <h2 className="text-13pt font-semibold text-white/80">
              智能助理
            </h2>
          </div>
          <div className="flex-1 flex items-center justify-center">
            <p className="text-10.5pt font-normal text-white/20">
              P5 阶段实现
            </p>
          </div>
        </div>
      </main>

      {/* ═══════ 底部状态栏 ═══════ */}
      <StatusBar />
    </div>
  );
}
