import { useState } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import toast from 'react-hot-toast'
import { ArrowLeft, Library } from 'lucide-react'
import { getFinding, createFinding, updateFinding } from '@/api/findings'
import { getProject } from '@/api/projects'
import { listReportTemplates } from '@/api/report-templates'
import { Finding, FindingTemplate } from '@/types/finding'
import { ManifestField } from '@/types/template'
import { FindingForm } from '@/components/findings/FindingForm'
import { LibraryPicker } from '@/components/findings/LibraryPicker'
import { Button } from '@/components/ui/Button'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { Card } from '@/components/ui/Card'

export default function FindingEdit() {
  const { id: projectId, fid } = useParams<{ id: string; fid: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const isNew = !fid || fid === 'new'
  const [pickerOpen, setPickerOpen] = useState(false)
  const [prefill, setPrefill] = useState<Partial<Finding> | undefined>(undefined)
  const [prefillTemplateId, setPrefillTemplateId] = useState<string | undefined>(undefined)
  const [formKey, setFormKey] = useState(0)

  const { data: projectData } = useQuery({
    queryKey: ['project', projectId],
    queryFn: () => getProject(projectId!),
    enabled: !!projectId,
  })

  const { data: findingData, isLoading: loadingFinding } = useQuery({
    queryKey: ['finding', projectId, fid],
    queryFn: () => getFinding(projectId!, fid!),
    enabled: !!projectId && !isNew,
  })

  const { data: templatesData } = useQuery({
    queryKey: ['report-templates-all'],
    queryFn: () => listReportTemplates({ limit: 100 }),
  })

  const project = projectData?.data
  const finding = findingData?.data
  const allTemplates = templatesData?.data ?? []

  // Find custom finding fields from the project's template
  let customFields: ManifestField[] = []
  if (project?.default_docx_template_id || project?.default_pdf_template_id) {
    const templateId = project.default_docx_template_id || project.default_pdf_template_id
    const tmpl = allTemplates.find((t) => t.id === templateId)
    customFields = tmpl?.manifest?.custom_finding_fields ?? []
  }

  const createMutation = useMutation({
    mutationFn: (data: Partial<Finding>) =>
      createFinding(projectId!, { ...data, template_id: prefillTemplateId }),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ['findings', projectId] })
      queryClient.invalidateQueries({ queryKey: ['project', projectId] })
      toast.success('Finding created')
      navigate(`/projects/${projectId}/findings/${res.data.id}`)
    },
    onError: (err: any) => toast.error(err?.response?.data?.detail ?? 'Failed to create finding'),
  })

  const updateMutation = useMutation({
    mutationFn: (data: Partial<Finding>) => updateFinding(projectId!, fid!, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['finding', projectId, fid] })
      queryClient.invalidateQueries({ queryKey: ['findings', projectId] })
      toast.success('Finding saved')
    },
    onError: (err: any) => toast.error(err?.response?.data?.detail ?? 'Failed to save finding'),
  })

  const handleSubmit = async (data: Partial<Finding>) => {
    if (isNew) {
      await createMutation.mutateAsync(data)
    } else {
      await updateMutation.mutateAsync(data)
    }
  }

  const handleTemplateSelect = (template: FindingTemplate) => {
    setPrefillTemplateId(template.id)
    setPrefill({
      template_id: template.id,
      title: template.title,
      severity: template.severity,
      cvss_vector: template.cvss_vector ?? null,
      cvss_score: template.cvss_score ?? null,
      cvss_version: template.cvss_version ?? '3.1',
      description: template.description ?? '',
      impact: template.impact ?? '',
      steps_to_reproduce: template.steps_to_reproduce ?? '',
      recommendation: template.recommendation ?? '',
      references: template.references ?? '',
      affected_assets: template.affected_assets ?? [],
      custom_fields: template.custom_fields ?? {},
    })
    setFormKey((k) => k + 1)
  }

  if (!isNew && loadingFinding) return <FullPageSpinner />

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <Link to={`/projects/${projectId}`}>
            <Button variant="ghost" size="sm">
              <ArrowLeft className="w-4 h-4" />
              Back to Project
            </Button>
          </Link>
          <div>
            <h2 className="text-xl font-semibold text-gray-900">
              {isNew ? 'New Finding' : `Edit Finding`}
            </h2>
            {project && (
              <p className="text-sm text-gray-500">{project.name}</p>
            )}
          </div>
        </div>
        {isNew && (
          <Button variant="secondary" size="sm" onClick={() => setPickerOpen(true)}>
            <Library className="w-4 h-4" />
            From Library
          </Button>
        )}
      </div>

      <Card>
        <FindingForm
          key={formKey}
          finding={isNew ? prefill as Finding | undefined : finding}
          customFields={customFields}
          projectId={projectId!}
          onSubmit={handleSubmit}
          isSaving={createMutation.isPending || updateMutation.isPending}
        />
      </Card>

      <LibraryPicker
        open={pickerOpen}
        onClose={() => setPickerOpen(false)}
        onSelect={handleTemplateSelect}
      />
    </div>
  )
}
