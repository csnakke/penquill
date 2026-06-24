import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { FolderOpen, AlertTriangle, Plus } from 'lucide-react'
import { listProjects } from '@/api/projects'
import { Card, CardHeader, CardTitle } from '@/components/ui/Card'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { SeverityBadge } from '@/components/findings/SeverityBadge'
import { formatDate } from '@/lib/utils'
import { Project } from '@/types/project'
import { Severity } from '@/types/finding'

const STATUS_VARIANT: Record<string, 'default' | 'info' | 'warning' | 'success'> = {
  draft: 'default',
  in_progress: 'info',
  review: 'warning',
  final: 'success',
}

function StatCard({ label, value, icon: Icon, color }: {
  label: string
  value: number | string
  icon: React.ElementType
  color: string
}) {
  return (
    <Card className="flex items-center gap-4">
      <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${color}`}>
        <Icon className="w-6 h-6 text-white" />
      </div>
      <div>
        <p className="text-2xl font-bold text-gray-900">{value}</p>
        <p className="text-sm text-gray-500">{label}</p>
      </div>
    </Card>
  )
}

export default function Dashboard() {
  const { data, isLoading } = useQuery({
    queryKey: ['projects'],
    queryFn: () => listProjects({ limit: 100 }),
  })

  const projects: Project[] = data?.data ?? []

  // Compute stats
  const totalFindings = projects.reduce((sum, p) => sum + (p.findings_count ?? 0), 0)
  const activeProjects = projects.filter((p) => p.status === 'in_progress').length
  const finalProjects = projects.filter((p) => p.status === 'final').length

  // Recent projects
  const recent = [...projects]
    .sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime())
    .slice(0, 6)

  if (isLoading) return <FullPageSpinner />

  return (
    <div className="space-y-6">
      {/* Stats */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard label="Total Projects" value={projects.length} icon={FolderOpen} color="bg-blue-500" />
        <StatCard label="Active Projects" value={activeProjects} icon={FolderOpen} color="bg-indigo-500" />
        <StatCard label="Total Findings" value={totalFindings} icon={AlertTriangle} color="bg-orange-500" />
        <StatCard label="Final Reports" value={finalProjects} icon={FolderOpen} color="bg-green-500" />
      </div>

      {/* Recent Projects */}
      <Card>
        <CardHeader>
          <CardTitle>Recent Projects</CardTitle>
          <Link to="/projects">
            <Button variant="secondary" size="sm">
              <Plus className="w-4 h-4" />
              New Project
            </Button>
          </Link>
        </CardHeader>

        {recent.length === 0 ? (
          <div className="text-center py-12 text-gray-400">
            <FolderOpen className="w-12 h-12 mx-auto mb-3 opacity-40" />
            <p className="text-base font-medium mb-2">No projects yet</p>
            <p className="text-sm mb-4">Create your first project to get started.</p>
            <Link to="/projects">
              <Button size="sm">
                <Plus className="w-4 h-4" />
                Create Project
              </Button>
            </Link>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {recent.map((project) => (
              <Link key={project.id} to={`/projects/${project.id}`}>
                <div className="border border-gray-200 rounded-xl p-4 hover:border-primary-500 hover:shadow-md transition-all group">
                  <div className="flex items-start justify-between mb-2">
                    <h3 className="font-semibold text-gray-900 group-hover:text-primary-500 truncate pr-2">
                      {project.name}
                    </h3>
                    <Badge variant={STATUS_VARIANT[project.status] ?? 'default'}>
                      {project.status.replace('_', ' ')}
                    </Badge>
                  </div>
                  {project.client_name && (
                    <p className="text-sm text-gray-500 mb-2">{project.client_name}</p>
                  )}
                  <div className="flex items-center justify-between text-xs text-gray-400">
                    <span>{project.findings_count ?? 0} findings</span>
                    <span>Updated {formatDate(project.updated_at)}</span>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </Card>
    </div>
  )
}
