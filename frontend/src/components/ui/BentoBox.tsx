/**
 * BentoBox — 大留白容器
 * 宪法 §2.2: 通过宽大 Padding 和背景阶梯差实现功能块视觉隔离
 */
interface BentoBoxProps {
  children: React.ReactNode;
  variant?: 'light' | 'dark' | 'card';
  className?: string;
}

export default function BentoBox({
  children,
  variant = 'card',
  className = '',
}: BentoBoxProps) {
  const variants = {
    light: 'bg-[#FBFBFD]',
    dark: 'bg-black',
    card: 'bg-[#1C1C1E]',
  };

  return (
    <div
      className={`rounded-bento-card p-bento ${variants[variant]} ${className}`}
    >
      {children}
    </div>
  );
}
