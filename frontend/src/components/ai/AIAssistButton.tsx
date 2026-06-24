import { Sparkles } from 'lucide-react'
import { cn } from '@/lib/utils'

interface AIAssistButtonProps {
  onClick: () => void
  className?: string
  label?: string
}

export function AIAssistButton({ onClick, className, label = 'AI Assist' }: AIAssistButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        'inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium rounded-lg',
        'bg-purple-100 text-purple-700 hover:bg-purple-200 transition-colors',
        className
      )}
    >
      <Sparkles className="w-3.5 h-3.5" />
      {label}
    </button>
  )
}
