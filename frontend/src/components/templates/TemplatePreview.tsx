import { ReportTemplate, ManifestField } from '@/types/template'
import { Badge } from '@/components/ui/Badge'

interface TemplatePreviewProps {
  template: ReportTemplate
}

const FIELD_TYPE_LABEL: Record<ManifestField['type'], string> = {
  text: 'Text',
  textarea: 'Long text',
  number: 'Number',
  date: 'Date',
  select: 'Select',
  table: 'Table',
  markdown: 'Markdown',
}

function FieldTable({ fields, title }: { fields: ManifestField[]; title: string }) {
  if (!fields?.length) return null
  return (
    <div>
      <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">{title}</h4>
      <table className="w-full text-sm border border-gray-200 rounded-lg overflow-hidden">
        <thead className="bg-gray-50">
          <tr>
            <th className="text-left px-3 py-2 text-xs font-medium text-gray-600">ID</th>
            <th className="text-left px-3 py-2 text-xs font-medium text-gray-600">Label</th>
            <th className="text-left px-3 py-2 text-xs font-medium text-gray-600">Type</th>
            <th className="text-left px-3 py-2 text-xs font-medium text-gray-600">Required</th>
          </tr>
        </thead>
        <tbody>
          {fields.map((f) => (
            <tr key={f.id} className="border-t border-gray-100">
              <td className="px-3 py-2 font-mono text-xs text-gray-600">{f.id}</td>
              <td className="px-3 py-2 text-gray-800">{f.label}</td>
              <td className="px-3 py-2 text-gray-500 text-xs">{FIELD_TYPE_LABEL[f.type] ?? f.type}</td>
              <td className="px-3 py-2">
                {f.required ? (
                  <span className="text-xs text-red-500 font-medium">Yes</span>
                ) : (
                  <span className="text-xs text-gray-400">No</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}

export function TemplatePreview({ template }: TemplatePreviewProps) {
  const { manifest } = template
  return (
    <div className="p-6 space-y-6 max-h-[70vh] overflow-y-auto">
      {/* Meta */}
      <div className="flex items-start justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h3 className="text-base font-semibold text-gray-900">{manifest.name}</h3>
            <Badge variant={template.format === 'docx' ? 'info' : 'warning'}>
              {template.format.toUpperCase()}
            </Badge>
            {template.is_builtin && (
              <Badge variant="default">Built-in</Badge>
            )}
          </div>
          {manifest.description && (
            <p className="text-sm text-gray-500">{manifest.description}</p>
          )}
        </div>
        <span className="text-xs text-gray-400 shrink-0">v{manifest.version}</span>
      </div>

      {/* Template file */}
      <div className="text-sm">
        <span className="text-gray-500">Template file: </span>
        <code className="text-xs bg-gray-100 px-1.5 py-0.5 rounded text-gray-700">
          {manifest.template_file}
        </code>
      </div>

      {/* Custom fields */}
      <FieldTable
        fields={manifest.custom_project_fields}
        title="Custom Project Fields"
      />
      <FieldTable
        fields={manifest.custom_finding_fields}
        title="Custom Finding Fields"
      />

      {/* Severity scheme */}
      {manifest.severity_scheme && manifest.severity_scheme.length > 0 && (
        <div>
          <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">
            Severity Scheme
          </h4>
          <div className="flex flex-wrap gap-2">
            {manifest.severity_scheme.map((s) => (
              <span
                key={s.id}
                className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium text-white"
                style={{ backgroundColor: s.color }}
              >
                {s.label}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Empty state */}
      {!manifest.custom_project_fields?.length &&
        !manifest.custom_finding_fields?.length && (
          <p className="text-sm text-gray-400 text-center py-4">
            No custom fields declared in this template.
          </p>
        )}
    </div>
  )
}
