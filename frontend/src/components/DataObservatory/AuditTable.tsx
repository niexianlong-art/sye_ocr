/**
 * 左侧数据观测台 — 审计记录表格
 *
 * 宪法 §2.2: Stretch 自伸缩，防 `...` 截断
 * 宪法 §2.3: 异常行微光红衬底 + 3px #FF453A 左边缘
 * 宪法 §2.4: Tab 导航 + Enter 核销 (P3 实现纯键盘)
 * 宪法 §4.1: 虚拟滚动 (P3 集成 react-window)
 */
import { motion, AnimatePresence } from 'framer-motion';
import { useUploadStore } from '../../stores/uploadStore';
import type { AuditRecord } from '../../api/client';

const COLUMNS = [
  { key: 'record_id', label: 'ID', width: 'w-14' },
  { key: 'associated_no', label: '关联单号', width: 'flex-1 min-w-[140px]' },
  { key: 'total_amount', label: '金额', width: 'w-28 text-right' },
  { key: 'status', label: '状态', width: 'w-28' },
  { key: 'anomaly_type', label: '异常类型', width: 'w-40' },
];

function AuditRow({ record, index }: { record: AuditRecord; index: number }) {
  const isAnomaly = record.is_anomaly;

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: index * 0.03, duration: 0.25 }}
      className={`
        flex items-center gap-2 px-4 py-2.5 border-b border-[#38383A]/30
        transition-colors duration-300
        ${isAnomaly
          ? 'bg-[rgba(255,69,58,0.02)] border-l-[3px] border-l-[#FF453A]'
          : 'border-l-[3px] border-l-transparent hover:bg-white/[0.02]'
        }
      `}
    >
      {/* 宪法 §2.1: 数据内容 font-normal (400) */}
      <span className="w-14 text-10.5pt font-normal text-white/40 font-mono">
        {record.record_id}
      </span>
      <span className="flex-1 min-w-[140px] text-10.5pt font-normal text-white/80 data-table-cell">
        {record.associated_no || '—'}
      </span>
      <span className={`w-28 text-10.5pt font-normal text-right font-mono ${isAnomaly ? 'text-[#FF453A]/80' : 'text-white/70'}`}>
        ¥{Number(record.total_amount).toLocaleString('zh-CN', { minimumFractionDigits: 2 })}
      </span>
      <span className="w-28 text-10.5pt font-normal">
        <StatusBadge status={record.status} />
      </span>
      <span className="w-40 text-10.5pt font-normal text-[#FF453A]/70">
        {record.anomaly_type ? formatAnomalyType(record.anomaly_type) : '—'}
      </span>
    </motion.div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    pending: 'bg-white/10 text-white/50',
    ocr_done: 'bg-[#0071E3]/20 text-[#0071E3]',
    llm_done: 'bg-[#30D158]/20 text-[#30D158]',
    audited: 'bg-[#30D158]/20 text-[#30D158]',
    anomaly: 'bg-[#FF453A]/20 text-[#FF453A]',
  };
  const labels: Record<string, string> = {
    pending: '等待',
    ocr_done: 'OCR完成',
    llm_done: 'LLM完成',
    audited: '已核销',
    anomaly: '异常',
  };

  return (
    <span className={`inline-block px-2 py-0.5 rounded text-9pt font-semibold ${colors[status] || 'bg-white/10 text-white/50'}`}>
      {labels[status] || status}
    </span>
  );
}

function formatAnomalyType(type: string): string {
  const map: Record<string, string> = {
    amount_mismatch: '金额不符',
    handwriting_edit: '手写涂改',
    stamp_override: '印章拦截',
    has_invoice_no_goods: '有票无货',
  };
  return map[type] || type;
}

export default function AuditTable() {
  const { records, debugLevel } = useUploadStore();

  if (!records.length && !debugLevel) {
    return (
      <div className="flex items-center justify-center h-full text-13pt font-normal text-white/20">
        <span>选择调试档位，点击"模拟上传"开始演示</span>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* 表头 — 宪法 §2.1: font-semibold (600) */}
      <div className="flex items-center gap-2 px-4 py-2.5 border-b border-[#38383A]">
        {COLUMNS.map((col) => (
          <span
            key={col.key}
            className={`${col.width} text-10.5pt font-semibold text-white/40 uppercase tracking-wider`}
          >
            {col.label}
          </span>
        ))}
      </div>

      {/* 数据行 — 宪法 §4.1: 后续集成 react-window 虚拟滚动 */}
      <div className="flex-1 overflow-y-auto">
        <AnimatePresence>
          {records.map((record, index) => (
            <AuditRow key={record.record_id} record={record} index={index} />
          ))}
        </AnimatePresence>
      </div>
    </div>
  );
}
