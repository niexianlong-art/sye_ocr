/**
 * 上传进度 / 状态摘要
 *
 * 显示:
 * - 批次 ID
 * - DebugLevel 档位
 * - SEMI_MOCK: LLM 调用延迟
 * - 异常记录数
 */
import { useUploadStore } from '../../stores/uploadStore';

export default function UploadProgress() {
  const { records, batchId, debugLevel, llmLatencyMs, loading, error } = useUploadStore();

  if (!records.length && !loading && !error) return null;

  const anomalyCount = records.filter((r) => r.is_anomaly).length;

  return (
    <div className="flex items-center gap-4 text-10.5pt border-t border-[#38383A] pt-3 mt-3">
      {loading && (
        <span className="flex items-center gap-2 text-[#0071E3] font-semibold">
          <span className="inline-block w-2 h-2 rounded-full bg-[#0071E3] animate-pulse" />
          处理中...
        </span>
      )}

      {error && (
        <span className="text-[#FF453A] font-semibold">
          ⚠ {error}
        </span>
      )}

      {batchId && (
        <span className="text-white/40 font-normal">
          批次: <span className="text-white/70">{batchId}</span>
        </span>
      )}

      {debugLevel && (
        <span className="text-white/40 font-normal">
          模式: <span className="text-white/70">{debugLevel}</span>
        </span>
      )}

      {records.length > 0 && !loading && (
        <span className="text-white/40 font-normal">
          记录: <span className="text-white/70">{records.length} 条</span>
        </span>
      )}

      {anomalyCount > 0 && (
        <span className="text-[#FF453A] font-semibold">
          ⚠ 异常: {anomalyCount} 条
        </span>
      )}

      {llmLatencyMs !== null && (
        <span className="text-white/40 font-normal">
          LLM 延迟: <span className="text-[#30D158]">{llmLatencyMs}ms</span>
        </span>
      )}
    </div>
  );
}
