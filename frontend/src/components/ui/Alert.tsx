import { HTMLAttributes } from 'react'
import { AlertCircle, CheckCircle, Info, XCircle } from 'lucide-react'
import { cn } from '@/lib/utils'

type AlertVariant = 'info' | 'success' | 'warning' | 'error'

interface AlertProps extends HTMLAttributes<HTMLDivElement> {
  variant?: AlertVariant
  title?: string
}

const config: Record<AlertVariant, { icon: typeof Info; classes: string }> = {
  info: { icon: Info, classes: 'bg-blue-50 text-blue-800 border-blue-200' },
  success: { icon: CheckCircle, classes: 'bg-green-50 text-green-800 border-green-200' },
  warning: { icon: AlertCircle, classes: 'bg-yellow-50 text-yellow-800 border-yellow-200' },
  error: { icon: XCircle, classes: 'bg-red-50 text-red-800 border-red-200' },
}

export function Alert({ variant = 'info', title, children, className, ...props }: AlertProps) {
  const { icon: Icon, classes } = config[variant]
  return (
    <div
      className={cn('flex gap-3 p-4 rounded-lg border', classes, className)}
      role="alert"
      {...props}
    >
      <Icon className="w-5 h-5 flex-shrink-0 mt-0.5" />
      <div className="flex-1 text-sm">
        {title && <p className="font-semibold mb-1">{title}</p>}
        {children}
      </div>
    </div>
  )
}
