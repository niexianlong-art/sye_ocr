/**
 * DebugLevel 三档切换开关 — Apple Segmented Control 风格
 *
 * 宪法 §3.3 / P1 DebugLevel 策略路由
 * 允许操作员聂文龙一键切换测试档位
 */
import { motion } from 'framer-motion';
import { useDebugStore } from '../../stores/debugStore';
import type { DebugLevel } from '../../api/client';

const LEVELS: { value: DebugLevel; label: string; desc: string; icon: string }[] = [
  {
    value: 'PURE_MOCK',
    label: '纯伪造',
    desc: '无需外部依赖，本地即时返回',
    icon: '⚪',
  },
  {
    value: 'SEMI_MOCK',
    label: '半模拟',
    desc: '跳过OCR，预设文本 → 云端LLM',
    icon: '🔄',
  },
  {
    value: 'FULL_PROD',
    label: '全真实',
    desc: '完整 PaddleOCR + LLM 管线',
    icon: '🔵',
  },
];

export default function DebugLevelSwitch() {
  const level = useDebugStore((s) => s.level);
  const setLevel = useDebugStore((s) => s.setLevel);

  return (
    <div className="flex flex-col gap-1">
      {/* 宪法 §2.1: 标签用 font-semibold (600) */}
      <span className="text-9pt font-semibold text-white/50 uppercase tracking-wider">
        调试模式
      </span>

      {/* Segmented Control */}
      <div className="flex rounded-pill bg-[#2C2C2E] p-0.5 gap-0.5">
        {LEVELS.map((item) => {
          const isActive = level === item.value;
          return (
            <button
              key={item.value}
              onClick={() => setLevel(item.value)}
              className={`
                relative flex-1 flex flex-col items-center px-3 py-1.5 rounded-pill
                text-10.5pt transition-colors duration-200
                ${isActive ? 'text-white' : 'text-white/50 hover:text-white/80'}
              `}
            >
              {/* 选中态背景滑块 */}
              {isActive && (
                <motion.div
                  layoutId="debug-bg"
                  className="absolute inset-0 rounded-pill bg-[#0071E3]"
                  transition={{ type: 'spring', stiffness: 400, damping: 30 }}
                />
              )}
              <span className="relative z-10 flex items-center gap-1.5 whitespace-nowrap">
                <span className="text-9pt">{item.icon}</span>
                <span className="font-semibold">{item.label}</span>
              </span>
              <span className="relative z-10 text-8pt font-normal text-white/40 whitespace-nowrap">
                {item.desc}
              </span>
            </button>
          );
        })}
      </div>
    </div>
  );
}
