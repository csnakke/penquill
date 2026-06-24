import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { Search } from 'lucide-react'
import { listFindingTemplates } from '@/api/finding-templates'
import { FindingTemplate } from '@/types/finding'
import { Modal } from '@/components/ui/Modal'
import { SeverityBadge } from '@/components/findings/SeverityBadge'
import { Button } from '@/components/ui/Button'
import { FullPageSpinner } from '@/components/ui/Spinner'

const SEVERITIES = ['critical', 'high', 'medium', 'low', 'info']

interface LibraryPickerProps {
  open: boolean
  onClose: () => void
  onSelect: (template: FindingTemplate) => void
}

export function LibraryPicker({ open, onClose, onSelect }: LibraryPickerProps) {
  const [search, setSearch] = useState('')
  const [severity, setSeverity] = useState('')

  const { data, isLoading } = useQuery({
    queryKey: ['finding-templates', 500],
    queryFn: () => listFindingTemplates({ limit: 500 }),
    enabled: open,
  })

  const templates: FindingTemplate[] = (data?.data ?? []).filter((t) => {
    const matchesSeverity = !severity || t.severity === severity
    const matchesSearch = !search || t.title.toLowerCase().includes(search.toLowerCase())
    return matchesSeverity && matchesSearch
  })

  const handleSelect = (t: FindingTemplate) => {
    onSelect(t)
    onClose()
    setSearch('')
    setSeverity('')
  }

  return (
    <Modal open={open} onClose={onClose} title="Add from Library" size="2xl">
      <div className="flex flex-col" style={{ maxHeight: '70vh' }}>
        {/* Filters */}
        <div className="flex gap-3 p-4 border-b border-gray-200">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search templates..."
              className="w-full pl-9 pr-3 py-2 text-sm border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
              autoFocus
            />
          </div>
          <select
            value={severity}
            onChange={(e) => setSeverity(e.target.value)}
            className="text-sm border border-gray-300 rounded-lg px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option value="">All severities</option>
            {SEVERITIES.map((s) => (
              <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>
            ))}
          </select>
        </div>

        {/* Template list */}
        <div className="overflow-y-auto flex-1">
          {isLoading ? (
            <FullPageSpinner />
          ) : templates.length === 0 ? (
            <div className="text-center py-12 text-gray-400 text-sm">
              {search || severity ? 'No templates match your filter.' : 'No templates in library yet.'}
            </div>
          ) : (
            <table className="w-full text-sm">
              <thead className="sticky top-0 bg-gray-50 border-b border-gray-200">
                <tr>
                  <th className="text-left px-6 py-3 font-medium text-gray-600">Title</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">Severity</th>
                  <th className="text-left px-4 py-3 font-medium text-gray-600">CVSS</th>
                  <th className="px-4 py-3" />
                </tr>
              </thead>
              <tbody>
                {templates.map((t) => (
                  <tr
                    key={t.id}
                    className="border-b border-gray-100 hover:bg-blue-50 cursor-pointer transition-colors"
                    onClick={() => handleSelect(t)}
                  >
                    <td className="px-6 py-3 font-medium text-gray-900">{t.title}</td>
                    <td className="px-4 py-3">
                      <SeverityBadge severity={t.severity} />
                    </td>
                    <td className="px-4 py-3 text-gray-500">
                      {t.cvss_score != null ? t.cvss_score.toFixed(1) : '—'}
                    </td>
                    <td className="px-4 py-3">
                      <Button size="sm" variant="secondary" onClick={(e) => { e.stopPropagation(); handleSelect(t) }}>
                        Use
                      </Button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </div>
      </div>
    </Modal>
  )
}
