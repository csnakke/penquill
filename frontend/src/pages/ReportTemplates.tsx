import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { FileText, Lock, CheckCircle, LayoutTemplate, Download, BookOpen } from 'lucide-react'
import { listReportTemplates, deleteReportTemplate, downloadTemplateFile, downloadReferenceTemplate, downloadPdfStarter } from '@/api/report-templates'
import { ReportTemplate } from '@/types/template'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Modal } from '@/components/ui/Modal'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { TemplateUploader } from '@/components/templates/TemplateUploader'
import { TemplatePreview } from '@/components/templates/TemplatePreview'
import { formatDate } from '@/lib/utils'

const FORMAT_BADGE: Record<string, 'info' | 'warning'> = {
  docx: 'info',
  pdf: 'warning',
}

function triggerBlobDownload(blob: Blob, filename: string) {
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  a.click()
  window.URL.revokeObjectURL(url)
}

export default function ReportTemplates() {
  const [uploadOpen, setUploadOpen] = useState(false)
  const [previewTemplate, setPreviewTemplate] = useState<ReportTemplate | null>(null)
  const [downloadingGuide, setDownloadingGuide] = useState(false)
  const queryClient = useQueryClient()

  const handleDownloadGuide = async () => {
    setDownloadingGuide(true)
    try {
      const res = await downloadReferenceTemplate()
      triggerBlobDownload(res.data as Blob, 'penquill_reference_template.docx')
      toast.success('Template guide downloaded')
    } catch {
      toast.error('Failed to download template guide')
    } finally {
      setDownloadingGuide(false)
    }
  }

  const { data, isLoading } = useQuery({
    queryKey: ['report-templates'],
    queryFn: () => listReportTemplates({ limit: 200 }),
  })

  const templates: ReportTemplate[] = data?.data ?? []

  const deleteMutation = useMutation({
    mutationFn: deleteReportTemplate,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['report-templates'] })
      toast.success('Template deleted')
    },
    onError: (err: any) => {
      toast.error(err?.response?.data?.detail ?? 'Failed to delete template')
    },
  })

  const handleDelete = (t: ReportTemplate) => {
    if (window.confirm(`Delete template "${t.name}"? This cannot be undone.`)) {
      deleteMutation.mutate(t.id)
    }
  }

  const handleUploadSuccess = (template: ReportTemplate) => {
    queryClient.invalidateQueries({ queryKey: ['report-templates'] })
    toast.success(`Template "${template.name}" uploaded`)
    setUploadOpen(false)
  }

  if (isLoading) return <FullPageSpinner />

  const docxTemplates = templates.filter((t) => t.format === 'docx')
  const pdfTemplates = templates.filter((t) => t.format === 'pdf')

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Report Templates</h2>
          <p className="text-sm text-gray-500">
            Upload custom DOCX or HTML/CSS templates for export
          </p>
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="secondary"
            onClick={handleDownloadGuide}
            disabled={downloadingGuide}
            className="flex items-center gap-1.5"
            title="Download DOCX placeholder reference guide"
          >
            <BookOpen className="w-4 h-4" />
            {downloadingGuide ? 'Downloading…' : 'Template Guide'}
          </Button>
          <Button variant="secondary" onClick={() => setUploadOpen(true)}>
            Upload Template
          </Button>
        </div>
      </div>

      {templates.length === 0 ? (
        <Card className="text-center py-16">
          <LayoutTemplate className="w-12 h-12 mx-auto mb-3 text-gray-300" />
          <p className="text-lg font-medium text-gray-600 mb-2">No templates yet</p>
          <p className="text-sm text-gray-400 mb-4">
            Upload a .zip package to get started.
          </p>
          <div className="flex items-center justify-center gap-3">
            <Button variant="secondary" onClick={() => setUploadOpen(true)}>Upload Template</Button>
          </div>
        </Card>
      ) : (
        <div className="space-y-6">
          {[{ label: 'DOCX Templates', items: docxTemplates }, { label: 'PDF Templates', items: pdfTemplates }].map(
            ({ label, items }) =>
              items.length > 0 && (
                <div key={label}>
                  <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wide mb-3">
                    {label}
                  </h3>
                  <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
                    {items.map((t) => (
                      <TemplateCard
                        key={t.id}
                        template={t}
                        onPreview={() => setPreviewTemplate(t)}
                        onDelete={() => handleDelete(t)}
                        onDownloadReference={
                          t.is_builtin && t.format === 'docx'
                            ? async () => {
                                try {
                                  const res = await downloadTemplateFile(t.id)
                                  triggerBlobDownload(res.data as Blob, `${t.name.replace(/ /g, '_')}_template.docx`)
                                  toast.success('Template downloaded')
                                } catch {
                                  toast.error('Failed to download template')
                                }
                              }
                            : t.is_builtin && t.format === 'pdf'
                            ? async () => {
                                try {
                                  const res = await downloadPdfStarter()
                                  triggerBlobDownload(res.data as Blob, 'pdf_template_starter.zip')
                                  toast.success('Reference template downloaded')
                                } catch {
                                  toast.error('Failed to download reference template')
                                }
                              }
                            : undefined
                        }
                      />
                    ))}
                  </div>
                </div>
              )
          )}
        </div>
      )}

      {/* Upload modal */}
      <Modal
        open={uploadOpen}
        onClose={() => setUploadOpen(false)}
        title="Upload Report Template"
        size="md"
      >
        <div className="p-6">
          <p className="text-sm text-gray-500 mb-4">
            Upload a <code className="text-xs bg-gray-100 px-1 py-0.5 rounded">.zip</code> archive
            containing a <code className="text-xs bg-gray-100 px-1 py-0.5 rounded">manifest.yaml</code> and
            your template file (<code className="text-xs bg-gray-100 px-1 py-0.5 rounded">template.docx</code> or{' '}
            <code className="text-xs bg-gray-100 px-1 py-0.5 rounded">report.html</code>).
          </p>
          <TemplateUploader onSuccess={handleUploadSuccess} />
        </div>
      </Modal>

      {/* Manifest preview modal */}
      {previewTemplate && (
        <Modal
          open
          onClose={() => setPreviewTemplate(null)}
          title={`Template: ${previewTemplate.name}`}
          size="lg"
        >
          <TemplatePreview template={previewTemplate} />
        </Modal>
      )}
    </div>
  )
}

function TemplateCard({
  template,
  onPreview,
  onDelete,
  onDownloadReference,
}: {
  template: ReportTemplate
  onPreview: () => void
  onDelete: () => void
  onDownloadReference?: () => void
}) {
  return (
    <Card className="relative flex flex-col gap-3">
      {/* Header */}
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <FileText className="w-5 h-5 text-gray-400 shrink-0" />
          <div className="min-w-0">
            <p className="font-medium text-gray-900 truncate">{template.name}</p>
            <p className="text-xs text-gray-400">v{template.version}</p>
          </div>
        </div>
        <div className="flex items-center gap-1 shrink-0">
          <Badge variant={FORMAT_BADGE[template.format] ?? 'default'}>
            {template.format.toUpperCase()}
          </Badge>
          {template.is_builtin && (
            <span title="Built-in template" className="text-gray-400">
              <Lock className="w-3.5 h-3.5" />
            </span>
          )}
          {template.is_active && (
            <span title="Active" className="text-green-500">
              <CheckCircle className="w-3.5 h-3.5" />
            </span>
          )}
        </div>
      </div>

      {/* Description */}
      {template.manifest?.description && (
        <p className="text-xs text-gray-500 line-clamp-2">{template.manifest.description}</p>
      )}

      {/* Custom fields summary */}
      <div className="flex items-center gap-3 text-xs text-gray-400">
        <span>{template.manifest?.custom_project_fields?.length ?? 0} project fields</span>
        <span>·</span>
        <span>{template.manifest?.custom_finding_fields?.length ?? 0} finding fields</span>
      </div>

      <p className="text-xs text-gray-300">{formatDate(template.created_at)}</p>

      {/* Actions */}
      <div className="flex items-center gap-1 pt-1 border-t border-gray-100 flex-wrap">
        <button
          onClick={onPreview}
          className="flex-1 text-xs text-center text-primary-600 hover:text-primary-700 font-medium py-1 rounded"
        >
          View Manifest
        </button>
        {onDownloadReference && (
          <>
            <span className="text-gray-200">|</span>
            <button
              onClick={onDownloadReference}
              className="flex-1 text-xs text-center text-teal-600 hover:text-teal-800 font-medium py-1 rounded flex items-center justify-center gap-1"
              title="Download template file"
            >
              <Download className="w-3 h-3" />
              Reference
            </button>
          </>
        )}
        {!template.is_builtin && (
          <>
            <span className="text-gray-200">|</span>
            <button
              onClick={onDelete}
              className="flex-1 text-xs text-center text-red-500 hover:text-red-700 font-medium py-1 rounded"
            >
              Delete
            </button>
          </>
        )}
      </div>
    </Card>
  )
}
