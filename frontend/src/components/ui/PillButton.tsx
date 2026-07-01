import { motion } from 'framer-motion';

/**
 * 宪法 §2.3: Apple 经典药丸按钮 — #0071E3 / border-radius pill
 */
interface PillButtonProps {
  children: React.ReactNode;
  onClick?: () => void;
  variant?: 'primary' | 'ghost';
  disabled?: boolean;
  className?: string;
}

export default function PillButton({
  children,
  onClick,
  variant = 'primary',
  disabled = false,
  className = '',
}: PillButtonProps) {
  const base =
    'inline-flex items-center justify-center px-6 py-2 text-13pt font-semibold rounded-pill transition-all duration-200';

  const variants = {
    primary:
      'bg-[#0071E3] text-white hover:brightness-110 active:brightness-90',
    ghost:
      'bg-transparent text-[#0071E3] border border-[#0071E3] hover:bg-[#0071E3]/5',
  };

  return (
    <motion.button
      whileTap={{ scale: 0.97 }}
      className={`${base} ${variants[variant]} ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'} ${className}`}
      onClick={onClick}
      disabled={disabled}
    >
      {children}
    </motion.button>
  );
}
