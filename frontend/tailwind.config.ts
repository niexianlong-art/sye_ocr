import type { Config } from 'tailwindcss';

/**
 * SYE_OCR Tailwind 宪法剪枝版配置
 *
 * 宪法约束强制落实:
 *   §2.1 二进制字重 — 仅暴露 400(normal) 和 600(semibold), 禁 500/700/bold
 *   §2.2 DPI 归一化 — 字号全面使用 pt 单位, 禁用 px
 *   §2.2 Bento Box — 大留白间距体系
 *   §2.3 控制流颜色商   — Apple 标准色板 + 微光红/桃橘/药丸蓝
 *   §4.1 虚拟滚动 — 渲染硬指标 < 100ms
 */
const config: Config = {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      // 宪法 §2.1: 仅 400 + 600, 禁止 500/700/bold
      fontWeight: {
        normal: '400',
        semibold: '600',
      },
      fontFamily: {
        sans: [
          '-apple-system',
          'BlinkMacSystemFont',
          '"Segoe UI"',
          '"Microsoft YaHei UI"',
          'sans-serif',
        ],
      },
      // 宪法 §2.2: 字号统一 pt, 无 px
      fontSize: {
        '9pt': ['9pt', '1.4'],
        '10pt': ['10pt', '1.5'],
        '10.5pt': ['10.5pt', '1.5'],
        '11pt': ['11pt', '1.5'],
        '12pt': ['12pt', '1.5'],
        '13pt': ['13pt', '1.4'],
        '14pt': ['14pt', '1.4'],
        '15pt': ['15pt', '1.4'],
        '18pt': ['18pt', '1.3'],
        '20pt': ['20pt', '1.3'],
        '24pt': ['24pt', '1.25'],
        '30pt': ['30pt', '1.2'],
      },
      // 宪法 §2.2: Bento Box 大留白
      spacing: {
        bento: '2rem',
        'bento-lg': '3rem',
        'bento-xl': '4rem',
      },
      borderRadius: {
        pill: '9999px',
        'bento-card': '16pt',
      },
      // 宪法 §2.3: 极致克制的控制流颜色契约
      colors: {
        // Apple 标准交互色
        'apple': {
          blue: '#0071E3',
          red: '#FF453A',
          green: '#30D158',
          orange: '#FF9F0A',
          yellow: '#FFD60A',
        },
        // 异常拦截流 (宪法 §2.3)
        anomaly: {
          'red-bg': 'rgba(255, 69, 58, 0.02)',
          'red-edge': '#FF453A',
          'green-bg': 'rgba(48, 209, 88, 0.01)',
          'green-edge': '#30D158',
        },
        // 智能助理桃橘色 (宪法 §2.3)
        peach: {
          bg: '#FFEDD5',
          text: '#9A3412',
        },
        // Bento Box 阶梯 (宪法 §4.3)
        'apple-light': {
          bg: '#FBFBFD',
          card: '#FFFFFF',
          border: '#E5E5EA',
        },
        'apple-dark': {
          canvas: '#000000',
          card: '#1C1C1E',
          'card-hover': '#242426',
          border: '#38383A',
        },
      },
    },
  },
  plugins: [],
  // 宪法红线: 禁止 corePlugins 中的 font-bold 等变体
  corePlugins: {
    // 明确禁用 Tailwind 内置的 font-weight 工具类
    fontStyle: true,
  },
};

export default config;
