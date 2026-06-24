import { useState } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import {
  Edit2, Plus, FileText, FileDown,
  Calendar, User, Clock, ChevronDown, ChevronUp
} from 'lucide-react'
import {
  getProject,
  getProjectFindings,
  exportProject,
  reorderFindings,
} from '@/api/projects'
import { createFinding, deleteFinding } from '@/api/findings'
import { Finding, FindingTemplate, Severity } from '@/types/finding'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { FindingList } from '@/components/findings/FindingList'
import { SeverityBadge } from '@/components/findings/SeverityBadge'
import { LibraryPicker } from '@/components/findings/LibraryPicker'
import { formatDate, downloadBlob } from '@/lib/utils'
import { previewText } from '@/lib/markdown'

const STATUS_VARIANT: Record<string, 'default' | 'info' | 'warning' | 'success'> = {
  draft: 'default',
  in_progress: 'info',
  review: 'warning',
  final: 'success',
}

const SEVERITY_ORDER: Severity[] = ['critical', 'high', 'medium', 'low', 'info']

export default function ProjectDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [exportLoading, setExportLoading] = useState<'docx' | 'pdf' | null>(null)
  const [showSummary, setShowSummary] = useState(true)
  const [pickerOpen, setPickerOpen] = useState(false)

  const { data: projectData, isLoading: loadingProject } = useQuery({
    queryKey: ['project', id],
    queryFn: () => getProject(id!),
    enabled: !!id,
  })

  const { data: findingsData, isLoading: loadingFindings } = useQuery({
    queryKey: ['findings', id],
    queryFn: () => getProjectFindings(id!, { limit: 500 }),
    enabled: !!id,
  })

  const project = projectData?.data
  const findings: Finding[] = findingsData?.data ?? []

  // Severity counts
  const severityCounts = SEVERITY_ORDER.reduce((acc, sev) => {
    acc[sev] = findings.filter((f) => f.severity === sev).length
    return acc
  }, {} as Record<Severity, number>)

  const reorderMutation = useMutation({
    mutationFn: (order: { id: string; order_index: number }[]) =>
      reorderFindings(id!, order),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ['findings', id] }),
    onError: () => toast.error('Failed to reorder findings'),
  })

  const deleteMutation = useMutation({
    mutationFn: (fid: string) => deleteFinding(id!, fid),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['findings', id] })
      queryClient.invalidateQueries({ queryKey: ['project', id] })
      toast.success('Finding deleted')
    },
    onError: () => toast.error('Failed to delete finding'),
  })

  const handleExport = async (format: 'docx' | 'pdf') => {
    setExportLoading(format)
    try {
      const res = await exportProject(id!, format)
      const blob = new Blob([res.data], {
        type: format === 'docx'
          ? 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
          : 'application/pdf',
      })
      downloadBlob(blob, `${project?.name ?? 'report'}.${format}`)
      toast.success(`${format.toUpperCase()} exported successfully`)
    } catch {
      toast.error(`Failed to export ${format.toUpperCase()}`)
    } finally {
      setExportLoading(null)
    }
  }

  const addFromLibraryMutation = useMutation({
    mutationFn: (template: FindingTemplate) =>
      createFinding(id!, {
        title: template.title,
        severity: template.severity,
        template_id: template.id,
        cvss_vector: template.cvss_vector ?? undefined,
        cvss_score: template.cvss_score ?? undefined,
        cvss_version: template.cvss_version ?? '3.1',
        description: template.description ?? '',
        impact: template.impact ?? '',
        steps_to_reproduce: template.steps_to_reproduce ?? '',
        recommendation: template.recommendation ?? '',
        references: template.references ?? '',
        affected_assets: template.affected_assets ?? [],
        custom_fields: template.custom_fields ?? {},
      }),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ['findings', id] })
      queryClient.invalidateQueries({ queryKey: ['project', id] })
      toast.success('Finding added — edit it to add screenshots and project-specific details')
      navigate(`/projects/${id}/findings/${res.data.id}`)
    },
    onError: () => toast.error('Failed to add finding'),
  })

  const handleReorder = (reordered: Finding[]) => {
    const order = reordered.map((f, i) => ({ id: f.id, order_index: i }))
    reorderMutation.mutate(order)
  }

  const handleDelete = (fid: string) => {
    if (window.confirm('Delete this finding?')) {
      deleteMutation.mutate(fid)
    }
  }

  if (loadingProject) return <FullPageSpinner />
  if (!project) return (
    <div className="text-center py-20 text-gray-400">Project not found.</div>
  )

  return (
    <div className="space-y-6">
      {/* Project Header */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <h2 className="text-2xl font-bold text-gray-900">{project.name}</h2>
            <Badge variant={STATUS_VARIANT[project.status] ?? 'default'}>
              {project.status.replace('_', ' ')}
            </Badge>
          </div>
          {project.client_name && (
            <p className="text-gray-500 flex items-center gap-1.5 text-sm">
              <User className="w-4 h-4" />
              {project.client_name}
            </p>
          )}
          {(project.start_date || project.end_date) && (
            <p className="text-gray-400 text-sm flex items-center gap-1.5 mt-0.5">
              <Calendar className="w-4 h-4" />
              {formatDate(project.start_date)} — {formatDate(project.end_date)}
            </p>
          )}
        </div>
        <div className="flex items-center gap-2 flex-shrink-0">
          <Link to={`/projects/${id}/edit`}>
            <Button variant="secondary" size="sm">
              <Edit2 className="w-4 h-4" />
              Edit
            </Button>
          </Link>
          <Button
            variant="secondary"
            size="sm"
            loading={exportLoading === 'docx'}
            onClick={() => handleExport('docx')}
          >
            <FileText className="w-4 h-4" />
            Export DOCX
          </Button>
          <Button
            variant="secondary"
            size="sm"
            loading={exportLoading === 'pdf'}
            onClick={() => handleExport('pdf')}
          >
            <FileDown className="w-4 h-4" />
            Export PDF
          </Button>
        </div>
      </div>

      {/* Stats row */}
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3">
        <div className="bg-white border border-gray-200 rounded-xl p-4 text-center">
          <p className="text-2xl font-bold text-gray-900">{findings.length}</p>
          <p className="text-xs text-gray-500 mt-0.5">Total</p>
        </div>
        {SEVERITY_ORDER.map((sev) => (
          <div key={sev} className="bg-white border border-gray-200 rounded-xl p-4 text-center">
            <p className="text-2xl font-bold text-gray-900">{severityCounts[sev]}</p>
            <div className="mt-0.5 flex justify-center">
              <SeverityBadge severity={sev} />
            </div>
          </div>
        ))}
      </div>

      {/* Executive Summary */}
      {project.executive_summary && (
        <Card>
          <button
            className="flex items-center justify-between w-full text-left"
            onClick={() => setShowSummary(!showSummary)}
          >
            <CardTitle>Executive Summary</CardTitle>
            {showSummary ? <ChevronUp className="w-4 h-4 text-gray-400" /> : <ChevronDown className="w-4 h-4 text-gray-400" />}
          </button>
          {showSummary && (
            <div
              className="mt-3 text-sm text-gray-600 prose"
              dangerouslySetInnerHTML={{ __html: project.executive_summary }}
            />
          )}
        </Card>
      )}

      {/* Findings */}
      <Card>
        <CardHeader>
          <CardTitle>Findings ({findings.length})</CardTitle>
          <Button size="sm" onClick={() => setPickerOpen(true)} loading={addFromLibraryMutation.isPending}>
            <Plus className="w-4 h-4" />
            Add Finding
          </Button>
        </CardHeader>
        {loadingFindings ? (
          <FullPageSpinner />
        ) : (
          <FindingList
            findings={findings}
            projectId={id!}
            onReorder={handleReorder}
            onDelete={handleDelete}
          />
        )}
      </Card>

      <LibraryPicker
        open={pickerOpen}
        onClose={() => setPickerOpen(false)}
        onSelect={(template) => {
          setPickerOpen(false)
          addFromLibraryMutation.mutate(template)
        }}
      />

      {/* Metadata footer */}
      <div className="flex items-center gap-4 text-xs text-gray-400">
        <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> Created {formatDate(project.created_at)}</span>
        <span className="flex items-center gap-1"><Clock className="w-3.5 h-3.5" /> Updated {formatDate(project.updated_at)}</span>
      </div>
    </div>
  )
}
