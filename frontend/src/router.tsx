import { createBrowserRouter, Navigate } from 'react-router-dom'
import { ProtectedRoute } from '@/components/layout/ProtectedRoute'
import Dashboard from '@/pages/Dashboard'
import ProjectList from '@/pages/ProjectList'
import ProjectDetail from '@/pages/ProjectDetail'
import ProjectEdit from '@/pages/ProjectEdit'
import FindingEdit from '@/pages/FindingEdit'
import FindingTemplateLibrary from '@/pages/FindingTemplateLibrary'
import ReportTemplates from '@/pages/ReportTemplates'
import Settings from '@/pages/Settings'

export const router = createBrowserRouter([
  { path: '/login', element: <Navigate to="/" replace /> },
  {
    element: <ProtectedRoute />,
    children: [
      { path: '/', element: <Dashboard /> },
      { path: '/projects', element: <ProjectList /> },
      { path: '/projects/:id', element: <ProjectDetail /> },
      { path: '/projects/:id/edit', element: <ProjectEdit /> },
      { path: '/projects/:id/findings/new', element: <FindingEdit /> },
      { path: '/projects/:id/findings/:fid', element: <FindingEdit /> },
      { path: '/finding-templates', element: <FindingTemplateLibrary /> },
      { path: '/report-templates', element: <ReportTemplates /> },
      { path: '/settings', element: <Settings /> },
    ],
  },
])
