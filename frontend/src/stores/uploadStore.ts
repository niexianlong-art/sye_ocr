import { create } from 'zustand';
import type { AuditRecord, DebugLevel } from '../api/client';

/**
 * 上传结果状态 — 存储最近一次 mock 操作返回的记录
 */
interface UploadState {
  records: AuditRecord[];
  batchId: string | null;
  debugLevel: DebugLevel | null;
  llmLatencyMs: number | null;
  /** 是否为正在加载 */
  loading: boolean;
  /** 错误信息 */
  error: string | null;
  setResult: (result: {
    records: AuditRecord[];
    batchId: string;
    debugLevel: DebugLevel;
    llmLatencyMs: number | null;
  }) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clear: () => void;
}

export const useUploadStore = create<UploadState>((set) => ({
  records: [],
  batchId: null,
  debugLevel: null,
  llmLatencyMs: null,
  loading: false,
  error: null,
  setResult: (result) =>
    set({
      records: result.records,
      batchId: result.batchId,
      debugLevel: result.debugLevel,
      llmLatencyMs: result.llmLatencyMs,
      loading: false,
      error: null,
    }),
  setLoading: (loading) => set({ loading }),
  setError: (error) => set({ error, loading: false }),
  clear: () =>
    set({
      records: [],
      batchId: null,
      debugLevel: null,
      llmLatencyMs: null,
      loading: false,
      error: null,
    }),
}));
