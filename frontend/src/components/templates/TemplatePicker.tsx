import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { listReportTemplates } from '@/api/report-templates'
import { ReportTemplate, TemplateFormat } from '@/types/template'
import { Modal } from '@/components/ui/Modal'
import { Badge } from '@/components/ui/Badge'
import { Spinner } from '@/components/ui/Spinner'
import { Button } from '@/components/ui/Button'
import { cn } from '@/lib/utils'
import { Check, FileText } from 'lucide-react'

interface TemplatePickerProps {
  selectedId?: string | null
  format?: TemplateFormat
  onSelect: (template: ReportTemplate) => void
  trigger?: React.ReactNode
}

export function TemplatePicker({ selectedId, format, onSelect, trigger }: TemplatePickerProps) {
  const [open, setOpen] = useState(false)

  const { data, isLoading } = useQuery({
    queryKey: ['report-templates', format],
    queryFn: () => listReportTemplates({ format, limit: 100 }),
    enabled: open,
  })

  const templates = data?.data ?? []

  const handleSelect = (template: ReportTemplate) => {
    onSelect(template)
    setOpen(false)
  }

  return (
    <>
      <div onClick={() => setOpen(true)} className="cursor-pointer">
        {trigger ?? (
          <Button variant="secondary" size="sm" type="button">
            <FileText className="w-4 h-4" />
            Choose Template
          </Button>
        )}
      </div>

      <Modal open={open} onClose={() => setOpen(false)} title="Select Report Template" size="lg">
        <div className="p-4">
          {isLoading ? (
            <div className="flex justify-center py-8"><Spinner /></div>
          ) : templates.length === 0 ? (
            <div className="text-center py-8 text-gray-400">No templates available.</div>
          ) : (
            <div className="space-y-2">
              {templates.map((template) => (
                <button
                  key={template.id}
                  type="button"
                  onClick={() => handleSelect(template)}
                  className={cn(
                    'w-full flex items-center gap-3 px-4 py-3 rounded-lg border text-left transition-colors',
                    selectedId === template.id
                      ? 'border-primary-500 bg-blue-50'
                      : 'border-gray-200 hover:border-gray-300 hover:bg-gray-50'
                  )}
                >
                  {/* Selection indicator */}
                  <div className={cn(
                    'w-5 h-5 rounded-full border-2 flex items-center justify-center flex-shrink-0',
                    selectedId === template.id ? 'border-primary-500 bg-primary-500' : 'border-gray-300'
                  )}>
                    {selectedId === template.id && <Check className="w-3 h-3 text-white" />}
                  </div>

                  {/* Template info */}
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900">{template.name}</p>
                    {template.manifest.description && (
                      <p className="text-xs text-gray-400 mt-0.5 truncate">{template.manifest.description}</p>
                    )}
                  </div>

                  {/* Badges */}
                  <div className="flex items-center gap-2 flex-shrink-0">
                    <Badge variant={template.format === 'docx' ? 'info' : 'secondary'}>
                      {template.format.toUpperCase()}
                    </Badge>
                    {template.is_builtin && (
                      <Badge variant="default">Built-in</Badge>
                    )}
                    <span className="text-xs text-gray-400">v{template.version}</span>
                  </div>
                </button>
              ))}
            </div>
          )}
        </div>
      </Modal>
    </>
  )
}
