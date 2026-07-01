import { create } from 'zustand';
import type { DebugLevel } from '../api/client';

/**
 * DebugLevel 全局状态 — 操作员可随时切换
 *
 * 宪法 §3.3 / DebugLevel 策略:
 * - PURE_MOCK: 纯本地伪造
 * - SEMI_MOCK: OCR绕过 + 云LLM真实API
 * - FULL_PROD: 全真实流水线
 */
interface DebugState {
  level: DebugLevel;
  setLevel: (level: DebugLevel) => void;
  /** 最近的 LLM 调用延迟 (仅 SEMI_MOCK) */
  lastLatencyMs: number | null;
  setLastLatencyMs: (ms: number | null) => void;
}

export const useDebugStore = create<DebugState>((set) => ({
  level: 'SEMI_MOCK', // 默认半模拟，适合路演
  setLevel: (level) => set({ level }),
  lastLatencyMs: null,
  setLastLatencyMs: (ms) => set({ lastLatencyMs: ms }),
}));
