/**
 * 底部状态栏 — 显示调试模式、延迟、异常数
 */
import { useDebugStore } from '../stores/debugStore';
import { useUploadStore } from '../stores/uploadStore';

export default function StatusBar() {
  const level = useDebugStore((s) => s.level);
  const lastLatencyMs = useDebugStore((s) => s.lastLatencyMs);
  const records = useUploadStore((s) => s.records);

  const anomalyCount = records.filter((r) => r.is_anomaly).length;

  return (
    <div className="flex items-center justify-between px-4 py-1.5 bg-black/40 border-t border-[#38383A]">
      {/* 左: 调试模式 */}
      <div className="flex items-center gap-3 text-9pt font-normal text-white/30">
        <span>
          调试: <span className="font-semibold text-white/50">{level}</span>
        </span>
        {lastLatencyMs !== null && (
          <span>
            LLM延迟: <span className="font-semibold text-[#30D158]">{lastLatencyMs}ms</span>
          </span>
        )}
      </div>

      {/* 右: 统计 */}
      <div className="flex items-center gap-3 text-9pt font-normal text-white/30">
        {records.length > 0 && (
          <span>
            记录: <span className="font-semibold text-white/50">{records.length}</span>
          </span>
        )}
        {anomalyCount > 0 && (
          <span>
            异常: <span className="font-semibold text-[#FF453A]">{anomalyCount}</span>
          </span>
        )}
      </div>
    </div>
  );
}
