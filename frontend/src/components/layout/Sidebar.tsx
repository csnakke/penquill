import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  FolderOpen,
  BookOpen,
  FileText,
  Settings,
  Shield,
} from 'lucide-react'
import { cn } from '@/lib/utils'

const navItems = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard', exact: true },
  { to: '/projects', icon: FolderOpen, label: 'Projects' },
  { to: '/finding-templates', icon: BookOpen, label: 'Findings Library' },
  { to: '/report-templates', icon: FileText, label: 'Report Templates' },
  { to: '/settings', icon: Settings, label: 'Settings' },
]

export function Sidebar() {
  return (
    <aside className="w-64 flex-shrink-0 bg-primary-500 text-white flex flex-col">
      {/* Logo / Brand */}
      <div className="flex items-center gap-3 px-6 py-5 border-b border-primary-600">
        <Shield className="w-7 h-7 text-blue-300" />
        <span className="text-lg font-bold tracking-wide">PenQuill</span>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ to, icon: Icon, label, exact }) => (
          <NavLink
            key={to}
            to={to}
            end={exact}
            className={({ isActive }) =>
              cn(
                'flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors',
                isActive
                  ? 'bg-white/20 text-white'
                  : 'text-blue-100 hover:bg-white/10 hover:text-white'
              )
            }
          >
            <Icon className="w-5 h-5 flex-shrink-0" />
            {label}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="px-6 py-4 border-t border-primary-600 text-xs text-blue-300">
        v1.0.0
      </div>
    </aside>
  )
}
