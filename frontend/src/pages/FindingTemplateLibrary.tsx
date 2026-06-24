import { useState, useRef } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import toast from 'react-hot-toast'
import { Plus, Trash2, Edit2, Library, Tag, Download, Upload } from 'lucide-react'
import {
  listFindingTemplates,
  createFindingTemplate,
  updateFindingTemplate,
  deleteFindingTemplate,
  exportFindingTemplates,
  importFindingTemplates,
} from '@/api/finding-templates'
import { downloadBlob } from '@/lib/utils'
import { FindingTemplate, Severity } from '@/types/finding'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Modal } from '@/components/ui/Modal'
import { Badge } from '@/components/ui/Badge'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { MarkdownEditor } from '@/components/editor/MarkdownEditor'
import { SeverityBadge } from '@/components/findings/SeverityBadge'
import { formatDate } from '@/lib/utils'

const SEVERITY_OPTIONS = [
  { value: 'critical', label: 'Critical' },
  { value: 'high', label: 'High' },
  { value: 'medium', label: 'Medium' },
  { value: 'low', label: 'Low' },
  { value: 'info', label: 'Info' },
]

const schema = z.object({
  title: z.string().min(1, 'Title is required'),
  severity: z.enum(['critical', 'high', 'medium', 'low', 'info']),
  description: z.string().optional(),
  impact: z.string().optional(),
  steps_to_reproduce: z.string().optional(),
  recommendation: z.string().optional(),
  references: z.string().optional(),
  tags: z.string().optional(),
})

type FormValues = z.infer<typeof schema>

function templateToForm(t: FindingTemplate): FormValues {
  return {
    title: t.title,
    severity: t.severity,
    description: t.description ?? '',
    impact: t.impact ?? '',
    steps_to_reproduce: t.steps_to_reproduce ?? '',
    recommendation: t.recommendation ?? '',
    references: t.references ?? '',
    tags: t.tags?.join(', ') ?? '',
  }
}

function formToPayload(v: FormValues) {
  return {
    ...v,
    tags: v.tags ? v.tags.split(',').map((t) => t.trim()).filter(Boolean) : [],
  }
}

export default function FindingTemplateLibrary() {
  const [modalOpen, setModalOpen] = useState(false)
  const [editing, setEditing] = useState<FindingTemplate | null>(null)
  const [filterSeverity, setFilterSeverity] = useState('')
  const [importing, setImporting] = useState(false)
  const importInputRef = useRef<HTMLInputElement>(null)
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['finding-templates', filterSeverity],
    queryFn: () => listFindingTemplates({ limit: 500, ...(filterSeverity ? { severity: filterSeverity } : {}) }),
  })

  const templates: FindingTemplate[] = data?.data ?? []

  const { register, handleSubmit, control, reset, formState: { errors, isSubmitting } } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { severity: 'medium' },
  })

  const openCreate = () => {
    setEditing(null)
    reset({ severity: 'medium' })
    setModalOpen(true)
  }

  const openEdit = (t: FindingTemplate) => {
    setEditing(t)
    reset(templateToForm(t))
    setModalOpen(true)
  }

  const closeModal = () => {
    setModalOpen(false)
    setEditing(null)
    reset()
  }

  const saveMutation = useMutation({
    mutationFn: (v: FormValues) =>
      editing
        ? updateFindingTemplate(editing.id, formToPayload(v))
        : createFindingTemplate(formToPayload(v)),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['finding-templates'] })
      toast.success(editing ? 'Template updated' : 'Template created')
      closeModal()
    },
    onError: (err: any) => {
      toast.error(err?.response?.data?.detail ?? 'Failed to save template')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: deleteFindingTemplate,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['finding-templates'] })
      toast.success('Template deleted')
    },
    onError: () => toast.error('Failed to delete template'),
  })

  const handleDelete = (t: FindingTemplate) => {
    if (window.confirm(`Delete template "${t.title}"?`)) {
      deleteMutation.mutate(t.id)
    }
  }

  const handleExport = async () => {
    try {
      const res = await exportFindingTemplates()
      downloadBlob(new Blob([res.data], { type: 'application/json' }), 'findings_library.json')
      toast.success('Findings library exported')
    } catch {
      toast.error('Export failed')
    }
  }

  const handleImportFile = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setImporting(true)
    try {
      const res = await importFindingTemplates(file)
      const { created, skipped } = res.data
      queryClient.invalidateQueries({ queryKey: ['finding-templates'] })
      toast.success(`Imported ${created} finding${created !== 1 ? 's' : ''}${skipped ? ` (${skipped} skipped — already exist)` : ''}`)
    } catch {
      toast.error('Import failed — make sure the file is a valid findings_library.json')
    } finally {
      setImporting(false)
      if (importInputRef.current) importInputRef.current.value = ''
    }
  }

  if (isLoading) return <FullPageSpinner />

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">Findings Library</h2>
          <p className="text-sm text-gray-500">Reusable findings you can add to any project</p>
        </div>
        <div className="flex items-center gap-2">
          <input
            ref={importInputRef}
            type="file"
            accept=".json,application/json"
            className="hidden"
            onChange={handleImportFile}
          />
          <Button variant="secondary" onClick={() => importInputRef.current?.click()} loading={importing}>
            <Upload className="w-4 h-4" />
            Import
          </Button>
          <Button variant="secondary" onClick={handleExport}>
            <Download className="w-4 h-4" />
            Export
          </Button>
          <Button onClick={openCreate}>
            <Plus className="w-4 h-4" />
            New Finding
          </Button>
        </div>
      </div>

      {/* Filter bar */}
      <div className="flex items-center gap-3">
        <select
          value={filterSeverity}
          onChange={(e) => setFilterSeverity(e.target.value)}
          className="text-sm border border-gray-300 rounded-lg px-3 py-1.5 focus:outline-none focus:ring-2 focus:ring-primary-500"
        >
          <option value="">All severities</option>
          {SEVERITY_OPTIONS.map((o) => (
            <option key={o.value} value={o.value}>{o.label}</option>
          ))}
        </select>
        {filterSeverity && (
          <button
            onClick={() => setFilterSeverity('')}
            className="text-xs text-gray-400 hover:text-gray-600"
          >
            Clear
          </button>
        )}
      </div>

      {templates.length === 0 ? (
        <Card className="text-center py-16">
          <Library className="w-12 h-12 mx-auto mb-3 text-gray-300" />
          <p className="text-lg font-medium text-gray-600 mb-2">No findings yet</p>
          <p className="text-sm text-gray-400 mb-4">
            Build a library of common findings to speed up your reports.
          </p>
          <Button onClick={openCreate}>
            <Plus className="w-4 h-4" />
            Add First Finding
          </Button>
        </Card>
      ) : (
        <Card padding={false}>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-200 bg-gray-50">
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Title</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Severity</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">CVSS</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Tags</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Updated</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody>
                {templates.map((t) => (
                  <tr key={t.id} className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-3 font-medium text-gray-900">{t.title}</td>
                    <td className="px-4 py-3">
                      <SeverityBadge severity={t.severity} />
                    </td>
                    <td className="px-4 py-3 text-gray-500">
                      {t.cvss_score != null ? t.cvss_score.toFixed(1) : '—'}
                    </td>
                    <td className="px-4 py-3">
                      <div className="flex flex-wrap gap-1">
                        {t.tags?.map((tag) => (
                          <span
                            key={tag}
                            className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs bg-gray-100 text-gray-600"
                          >
                            <Tag className="w-2.5 h-2.5" />
                            {tag}
                          </span>
                        ))}
                      </div>
                    </td>
                    <td className="px-4 py-3 text-gray-400 text-xs">{formatDate(t.updated_at)}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-1">
                        <button
                          onClick={() => openEdit(t)}
                          className="p-1.5 text-gray-400 hover:text-primary-500 rounded"
                        >
                          <Edit2 className="w-4 h-4" />
                        </button>
                        <button
                          onClick={() => handleDelete(t)}
                          className="p-1.5 text-gray-400 hover:text-red-500 rounded"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      <Modal
        open={modalOpen}
        onClose={closeModal}
        title={editing ? 'Edit Finding' : 'New Finding'}
        size="lg"
      >
        <form
          onSubmit={handleSubmit((v) => saveMutation.mutate(v))}
          className="p-6 space-y-4 max-h-[70vh] overflow-y-auto"
        >
          <Input
            label="Title"
            required
            error={errors.title?.message}
            placeholder="e.g. SQL Injection in Login Form"
            {...register('title')}
          />
          <Controller
            name="severity"
            control={control}
            render={({ field }) => (
              <Select label="Severity" options={SEVERITY_OPTIONS} {...field} />
            )}
          />
          {(
            [
              { name: 'description',       label: 'Description',       placeholder: 'Describe the vulnerability...' },
              { name: 'impact',            label: 'Impact',            placeholder: 'Describe the business impact...' },
              { name: 'steps_to_reproduce',label: 'Steps to Reproduce',placeholder: 'Generic reproduction steps (screenshots are added per-project)' },
              { name: 'recommendation',    label: 'Recommendation',    placeholder: 'Remediation guidance...' },
              { name: 'references',        label: 'References',        placeholder: 'CVE IDs or URLs, one per line' },
            ] as const
          ).map(({ name, label, placeholder }) => (
            <div key={name}>
              <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
              <Controller
                name={name}
                control={control}
                render={({ field }) => (
                  <MarkdownEditor
                    content={field.value ?? ''}
                    onChange={field.onChange}
                    placeholder={placeholder}
                    fieldLabel={label}
                    showAI={false}
                    allowImages={false}
                  />
                )}
              />
            </div>
          ))}
          <Input
            label="Tags"
            placeholder="e.g. sqli, owasp-a1, web (comma-separated)"
            {...register('tags')}
          />
          <div className="flex gap-3 pt-2">
            <Button type="button" variant="secondary" onClick={closeModal} className="flex-1">
              Cancel
            </Button>
            <Button type="submit" loading={isSubmitting || saveMutation.isPending} className="flex-1">
              {editing ? 'Save Changes' : 'Create Template'}
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
