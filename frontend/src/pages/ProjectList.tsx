import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import toast from 'react-hot-toast'
import { Plus, Trash2, Edit2, FolderOpen } from 'lucide-react'
import { listProjects, createProject, deleteProject } from '@/api/projects'
import { Project } from '@/types/project'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Badge } from '@/components/ui/Badge'
import { Modal } from '@/components/ui/Modal'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { formatDate } from '@/lib/utils'

const schema = z.object({
  name: z.string().min(1, 'Project name is required'),
  client_name: z.string().optional(),
  status: z.enum(['draft', 'in_progress', 'review', 'final']).default('draft'),
  start_date: z.string().optional(),
  end_date: z.string().optional(),
})

type FormValues = z.infer<typeof schema>

const STATUS_VARIANT: Record<string, 'default' | 'info' | 'warning' | 'success'> = {
  draft: 'default',
  in_progress: 'info',
  review: 'warning',
  final: 'success',
}

export default function ProjectList() {
  const [createOpen, setCreateOpen] = useState(false)
  const navigate = useNavigate()
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['projects'],
    queryFn: () => listProjects({ limit: 200 }),
  })

  const projects: Project[] = data?.data ?? []

  const { register, handleSubmit, control, reset, formState: { errors, isSubmitting } } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: { status: 'draft' },
  })

  const createMutation = useMutation({
    mutationFn: (values: FormValues) => createProject(values),
    onSuccess: (res) => {
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      toast.success('Project created!')
      setCreateOpen(false)
      reset()
      navigate(`/projects/${res.data.id}/edit`)
    },
    onError: (err: any) => {
      toast.error(err?.response?.data?.detail ?? 'Failed to create project')
    },
  })

  const deleteMutation = useMutation({
    mutationFn: deleteProject,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['projects'] })
      toast.success('Project deleted')
    },
    onError: () => toast.error('Failed to delete project'),
  })

  const handleDelete = (id: string, name: string) => {
    if (window.confirm(`Delete project "${name}"? This cannot be undone.`)) {
      deleteMutation.mutate(id)
    }
  }

  if (isLoading) return <FullPageSpinner />

  return (
    <div className="space-y-4">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold text-gray-900">All Projects</h2>
          <p className="text-sm text-gray-500">{projects.length} project{projects.length !== 1 ? 's' : ''}</p>
        </div>
        <Button onClick={() => setCreateOpen(true)}>
          <Plus className="w-4 h-4" />
          New Project
        </Button>
      </div>

      {/* Project table */}
      {projects.length === 0 ? (
        <Card className="text-center py-16">
          <FolderOpen className="w-12 h-12 mx-auto mb-3 text-gray-300" />
          <p className="text-lg font-medium text-gray-600 mb-2">No projects yet</p>
          <p className="text-sm text-gray-400 mb-4">Create your first project.</p>
          <Button onClick={() => setCreateOpen(true)}>
            <Plus className="w-4 h-4" />
            Create Project
          </Button>
        </Card>
      ) : (
        <Card padding={false}>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-200 bg-gray-50">
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Project</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Client</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Status</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Findings</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Dates</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Updated</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody>
                {projects.map((p) => (
                  <tr key={p.id} className="border-b border-gray-100 hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-3">
                      <Link
                        to={`/projects/${p.id}`}
                        className="font-medium text-gray-900 hover:text-primary-500"
                      >
                        {p.name}
                      </Link>
                    </td>
                    <td className="px-4 py-3 text-gray-500">{p.client_name ?? '—'}</td>
                    <td className="px-4 py-3">
                      <Badge variant={STATUS_VARIANT[p.status] ?? 'default'}>
                        {p.status.replace('_', ' ')}
                      </Badge>
                    </td>
                    <td className="px-4 py-3 text-gray-600">{p.findings_count ?? 0}</td>
                    <td className="px-4 py-3 text-gray-400 text-xs">
                      {p.start_date ? formatDate(p.start_date) : '—'}
                      {p.end_date ? ` → ${formatDate(p.end_date)}` : ''}
                    </td>
                    <td className="px-4 py-3 text-gray-400 text-xs">{formatDate(p.updated_at)}</td>
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-1">
                        <Link to={`/projects/${p.id}/edit`}>
                          <button className="p-1.5 text-gray-400 hover:text-primary-500 rounded">
                            <Edit2 className="w-4 h-4" />
                          </button>
                        </Link>
                        <button
                          onClick={() => handleDelete(p.id, p.name)}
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

      {/* Create Modal */}
      <Modal open={createOpen} onClose={() => setCreateOpen(false)} title="Create New Project" size="md">
        <form
          onSubmit={handleSubmit((v) => createMutation.mutate(v))}
          className="p-6 space-y-4"
        >
          <Input
            label="Project Name"
            required
            error={errors.name?.message}
            placeholder="e.g. External Penetration Test"
            {...register('name')}
          />
          <Input
            label="Client Name"
            placeholder="e.g. Acme Corp"
            {...register('client_name')}
          />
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
          <div className="grid grid-cols-2 gap-3">
            <Input label="Start Date" type="date" {...register('start_date')} />
            <Input label="End Date" type="date" {...register('end_date')} />
          </div>
          <div className="flex gap-3 pt-2">
            <Button type="button" variant="secondary" onClick={() => setCreateOpen(false)} className="flex-1">
              Cancel
            </Button>
            <Button type="submit" loading={isSubmitting || createMutation.isPending} className="flex-1">
              Create Project
            </Button>
          </div>
        </form>
      </Modal>
    </div>
  )
}
