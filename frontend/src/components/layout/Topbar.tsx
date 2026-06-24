import { useLocation } from 'react-router-dom'

const routeTitles: Record<string, string> = {
  '/': 'Dashboard',
  '/projects': 'Projects',
  '/finding-templates': 'Template Library',
  '/report-templates': 'Report Templates',
  '/settings': 'Settings',
}

function getPageTitle(pathname: string): string {
  if (routeTitles[pathname]) return routeTitles[pathname]
  if (pathname.includes('/findings/new')) return 'New Finding'
  if (pathname.includes('/findings/')) return 'Edit Finding'
  if (pathname.includes('/edit')) return 'Edit Project'
  if (pathname.match(/^\/projects\/[^/]+$/)) return 'Project Detail'
  return 'PenQuill'
}

export function Topbar() {
  const location = useLocation()

  return (
    <header className="h-16 bg-white border-b border-gray-200 flex items-center px-6 flex-shrink-0">
      <h1 className="text-xl font-semibold text-gray-800">
        {getPageTitle(location.pathname)}
      </h1>
    </header>
  )
}
