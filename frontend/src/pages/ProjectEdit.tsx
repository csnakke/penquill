import { useState, useEffect } from 'react'
import { useParams, useNavigate, Link } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import toast from 'react-hot-toast'
import { ArrowLeft, Save } from 'lucide-react'
import {
  getProject,
  updateProject,
  getBranding,
  updateBranding,
} from '@/api/projects'
import { listReportTemplates } from '@/api/report-templates'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { Input } from '@/components/ui/Input'
import { Textarea } from '@/components/ui/Textarea'
import { Select } from '@/components/ui/Select'
import { Button } from '@/components/ui/Button'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { MarkdownEditor } from '@/components/editor/MarkdownEditor'
import { CustomFieldsRenderer } from '@/components/findings/CustomFieldsRenderer'
import { TemplatePicker } from '@/components/templates/TemplatePicker'
import { ManifestField } from '@/types/template'

const schema = z.object({
  name: z.string().min(1, 'Project name is required'),
  client_name: z.string().nullable().optional(),
  status: z.enum(['draft', 'in_progress', 'review', 'final']),
  start_date: z.string().nullable().optional(),
  end_date: z.string().nullable().optional(),
  scope: z.string().nullable().optional(),
  executive_summary: z.string().nullable().optional(),
  methodology: z.string().nullable().optional(),
  default_docx_template_id: z.string().nullable().optional(),
  default_pdf_template_id: z.string().nullable().optional(),
})

type FormValues = z.infer<typeof schema>

const brandingSchema = z.object({
  primary_color: z.string(),
  secondary_color: z.string(),
  footer_text: z.string().nullable().optional(),
  classification: z.string().nullable().optional(),
  header_text: z.string().nullable().optional(),
})

type BrandingValues = z.infer<typeof brandingSchema>

export default function ProjectEdit() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const isNew = !id || id === 'new'
  const [customFields, setCustomFields] = useState<ManifestField[]>([])
  const [customValues, setCustomValues] = useState<Record<string, any>>({})

  const { data: projectData, isLoading } = useQuery({
    queryKey: ['project', id],
    queryFn: () => getProject(id!),
    enabled: !!id && !isNew,
  })

  const { data: brandingData } = useQuery({
    queryKey: ['branding', id],
    queryFn: () => getBranding(id!),
    enabled: !!id && !isNew,
  })

  const project = projectData?.data
  const branding = brandingData?.data

  const { register, handleSubmit, control, setValue, watch, reset, formState: { errors, isSubmitting } } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: '',
      client_name: '',
      status: 'draft',
      start_date: '',
      end_date: '',
      scope: '',
      executive_summary: '',
      methodology: '',
      default_docx_template_id: null,
      default_pdf_template_id: null,
    },
  })

  const brandingForm = useForm<BrandingValues>({
    resolver: zodResolver(brandingSchema),
    defaultValues: {
      primary_color: '#1a3a5c',
      secondary_color: '#4a90d9',
      footer_text: '',
      classification: '',
      header_text: '',
    },
  })

  useEffect(() => {
    if (project) {
      reset({
        name: project.name,
        client_name: project.client_name ?? '',
        status: project.status,
        start_date: project.start_date ?? '',
        end_date: project.end_date ?? '',
        scope: project.scope ?? '',
        executive_summary: project.executive_summary ?? '',
        methodology: project.methodology ?? '',
        default_docx_template_id: project.default_docx_template_id,
        default_pdf_template_id: project.default_pdf_template_id,
      })
      setCustomValues(project.custom_fields ?? {})
    }
  }, [project, reset])

  useEffect(() => {
    if (branding) {
      brandingForm.reset({
        primary_color: branding.primary_color,
        secondary_color: branding.secondary_color,
        footer_text: branding.footer_text ?? '',
        classification: branding.classification ?? '',
        header_text: branding.header_text ?? '',
      })
    }
  }, [branding, brandingForm])

  const docxTemplateId = watch('default_docx_template_id')
  const pdfTemplateId = watch('default_pdf_template_id')

  // Load custom fields from selected template
  const { data: templatesData } = useQuery({
    queryKey: ['report-templates-all'],
    queryFn: () => listReportTemplates({ limit: 100 }),
  })
  const allTemplates = templatesData?.data ?? []

  useEffect(() => {
    const templateId = docxTemplateId || pdfTemplateId
    if (templateId) {
      const tmpl = allTemplates.find((t) => t.id === templateId)
      if (tmpl?.manifest?.custom_project_fields) {
        setCustomFields(tmpl.manifest.custom_project_fields)
      }
    }
  }, [docxTemplateId, pdfTemplateId, allTemplates])

  const updateMutation = useMutation({
    mutationFn: (values: FormValues) =>
      updateProject(id!, { ...values, custom_fields: customValues }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['project', id] })
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      toast.success('Project saved')
    },
    onError: (err: any) => toast.error(err?.response?.data?.detail ?? 'Save failed'),
  })

  const brandingMutation = useMutation({
    mutationFn: (values: BrandingValues) => updateBranding(id!, values),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['branding', id] })
      toast.success('Branding saved')
    },
    onError: () => toast.error('Failed to save branding'),
  })

  if (isLoading) return <FullPageSpinner />

  return (
    <div className="max-w-3xl mx-auto space-y-6">
      {/* Back link */}
      <div className="flex items-center gap-3">
        <Link to={id ? `/projects/${id}` : '/projects'}>
          <Button variant="ghost" size="sm">
            <ArrowLeft className="w-4 h-4" />
            Back
          </Button>
        </Link>
        <h2 className="text-xl font-semibold text-gray-900">
          {project ? `Edit: ${project.name}` : 'Edit Project'}
        </h2>
      </div>

      {/* Main form */}
      <form onSubmit={handleSubmit((v) => updateMutation.mutate(v))} className="space-y-6">
        <Card>
          <CardHeader><CardTitle>Project Details</CardTitle></CardHeader>
          <div className="space-y-4">
            <Input label="Project Name" required error={errors.name?.message} {...register('name')} />
            <div className="grid grid-cols-2 gap-4">
              <Input label="Client Name" {...register('client_name')} />
              <Controller
                name="status"
                control={control}
                render={({ field }) => (
                  <Select
                    label="Status"
                    options={[
                      { value: 'draft', label: 'Draft' },
                      { value: 'in_progress', label: 'In Progress' },
                      { value: 'review', label: 'Review' },
                      { value: 'final', label: 'Final' },
                    ]}
                    {...field}
                  />
                )}
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <Input label="Start Date" type="date" {...register('start_date')} />
              <Input label="End Date" type="date" {...register('end_date')} />
            </div>
          </div>
        </Card>

        <Card>
          <CardHeader><CardTitle>Report Templates</CardTitle></CardHeader>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm font-medium text-gray-700 mb-2">Default DOCX Template</p>
              <TemplatePicker
                selectedId={docxTemplateId}
                format="docx"
                onSelect={(t) => setValue('default_docx_template_id', t.id)}
              />
              {docxTemplateId && (
                <p className="text-xs text-gray-400 mt-1">
                  Selected: {allTemplates.find((t) => t.id === docxTemplateId)?.name ?? docxTemplateId}
                </p>
              )}
            </div>
            <div>
              <p className="text-sm font-medium text-gray-700 mb-2">Default PDF Template</p>
              <TemplatePicker
                selectedId={pdfTemplateId}
                format="pdf"
                onSelect={(t) => setValue('default_pdf_template_id', t.id)}
              />
              {pdfTemplateId && (
                <p className="text-xs text-gray-400 mt-1">
                  Selected: {allTemplates.find((t) => t.id === pdfTemplateId)?.name ?? pdfTemplateId}
                </p>
              )}
            </div>
          </div>
        </Card>

        <Card>
          <CardHeader><CardTitle>Scope &amp; Methodology</CardTitle></CardHeader>
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Scope</label>
              <Controller
                name="scope"
                control={control}
                render={({ field }) => (
                  <MarkdownEditor
                    content={field.value ?? ''}
                    onChange={field.onChange}
                    placeholder="Describe the engagement scope..."
                  />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Executive Summary</label>
              <Controller
                name="executive_summary"
                control={control}
                render={({ field }) => (
                  <MarkdownEditor
                    content={field.value ?? ''}
                    onChange={field.onChange}
                    placeholder="High-level summary for executives..."
                    fieldLabel="Executive Summary"
                    projectId={id}
                  />
                )}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Methodology</label>
              <Controller
                name="methodology"
                control={control}
                render={({ field }) => (
                  <MarkdownEditor
                    content={field.value ?? ''}
                    onChange={field.onChange}
                    placeholder="Describe your testing methodology..."
                  />
                )}
              />
            </div>
          </div>
        </Card>

        {customFields.length > 0 && (
          <Card>
            <CardHeader><CardTitle>Custom Fields</CardTitle></CardHeader>
            <CustomFieldsRenderer
              fields={customFields}
              values={customValues}
              onChange={(k, v) => setCustomValues((prev) => ({ ...prev, [k]: v }))}
            />
          </Card>
        )}

        <div className="flex justify-end">
          <Button type="submit" loading={updateMutation.isPending} size="lg">
            <Save className="w-4 h-4" />
            Save Project
          </Button>
        </div>
      </form>

      {/* Branding section (separate save) */}
      {id && (
        <form onSubmit={brandingForm.handleSubmit((v) => brandingMutation.mutate(v))}>
          <Card>
            <CardHeader><CardTitle>Branding</CardTitle></CardHeader>
            <div className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Primary Color</label>
                  <input
                    type="color"
                    className="w-full h-10 rounded border border-gray-300 cursor-pointer"
                    {...brandingForm.register('primary_color')}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Secondary Color</label>
                  <input
                    type="color"
                    className="w-full h-10 rounded border border-gray-300 cursor-pointer"
                    {...brandingForm.register('secondary_color')}
                  />
                </div>
              </div>
              <Input label="Header Text" {...brandingForm.register('header_text')} />
              <Input label="Footer Text" {...brandingForm.register('footer_text')} />
              <Input label="Classification" placeholder="e.g. CONFIDENTIAL" {...brandingForm.register('classification')} />
              <div className="flex justify-end">
                <Button type="submit" loading={brandingMutation.isPending} variant="secondary">
                  <Save className="w-4 h-4" />
                  Save Branding
                </Button>
              </div>
            </div>
          </Card>
        </form>
      )}
    </div>
  )
}
