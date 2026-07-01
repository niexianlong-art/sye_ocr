/**
 * 拖拽上传区 + 一键模拟按钮
 *
 * PURE_MOCK/SEMI_MOCK: 显示 "一键模拟上传" 按钮 + 数量选择器
 * FULL_PROD: 显示真实拖拽上传区 (宪法 4.1 流式切片)
 */
import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDebugStore } from '../../stores/debugStore';
import { useUploadStore } from '../../stores/uploadStore';
import { mockUpload, type DebugLevel } from '../../api/client';
import PillButton from '../ui/PillButton';

const DEPT_OPTIONS = [
  { value: 'FIN', label: '财务部 (FIN)' },
  { value: 'WS', label: '车间 (WS)' },
];

export default function DropZone() {
  const debugLevel = useDebugStore((s) => s.level);
  const setLastLatencyMs = useDebugStore((s) => s.setLastLatencyMs);
  const { setResult, setLoading, setError } = useUploadStore();

  const [deptId, setDeptId] = useState('FIN');
  const [count, setCount] = useState(5);
  const [isDragOver, setIsDragOver] = useState(false);

  const isMock = debugLevel !== 'FULL_PROD';

  const handleMockUpload = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await mockUpload({
        dept_id: deptId,
        debug_level: debugLevel,
        count,
      });
      setResult({
        records: res.records,
        batchId: res.batch_id,
        debugLevel: res.debug_level,
        llmLatencyMs: res.llm_latency_ms,
      });
      setLastLatencyMs(res.llm_latency_ms);
    } catch (err) {
      setError(err instanceof Error ? err.message : '上传失败');
    }
  };

  return (
    <div className="flex items-center gap-4">
      {/* 部门选择 */}
      <div className="flex items-center gap-2">
        <label className="text-10.5pt font-semibold text-white/60">部门</label>
        <select
          value={deptId}
          onChange={(e) => setDeptId(e.target.value)}
          className="bg-[#2C2C2E] text-white/90 text-10.5pt font-normal rounded-lg px-3 py-1.5 border border-[#38383A] focus:outline-none focus:border-[#0071E3]"
        >
          {DEPT_OPTIONS.map((opt) => (
            <option key={opt.value} value={opt.value}>
              {opt.label}
            </option>
          ))}
        </select>
      </div>

      {/* Mock模式: 数量选择 */}
      {isMock && (
        <div className="flex items-center gap-2">
          <label className="text-10.5pt font-semibold text-white/60">数量</label>
          <input
            type="number"
            min={1}
            max={50}
            value={count}
            onChange={(e) => setCount(Math.min(50, Math.max(1, Number(e.target.value))))}
            className="w-16 bg-[#2C2C2E] text-white/90 text-10.5pt font-normal rounded-lg px-3 py-1.5 border border-[#38383A] focus:outline-none focus:border-[#0071E3]"
          />
        </div>
      )}

      {/* Mock模式: 一键模拟上传 */}
      {isMock ? (
        <PillButton onClick={handleMockUpload}>
          {debugLevel === 'PURE_MOCK' ? '⚪ 模拟上传 (纯伪造)' : '🔄 模拟上传 (半模拟-云端LLM)'}
        </PillButton>
      ) : (
        /* FULL_PROD: 真实上传区 (P1 后半段实现) */
        <div
          onDragOver={(e) => { e.preventDefault(); setIsDragOver(true); }}
          onDragLeave={() => setIsDragOver(false)}
          onDrop={(e) => { e.preventDefault(); setIsDragOver(false); }}
          className={`
            px-6 py-3 rounded-pill border-2 border-dashed cursor-pointer
            text-10.5pt font-semibold transition-all duration-200
            ${isDragOver
              ? 'border-[#0071E3] bg-[#0071E3]/10 text-[#0071E3]'
              : 'border-[#38383A] text-white/40 hover:border-white/30'
            }
          `}
        >
          📄 拖入图片或点击选择
        </div>
      )}
    </div>
  );
}
