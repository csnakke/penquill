import { useState } from 'react'
import { ManifestField } from '@/types/template'
import { Input } from '@/components/ui/Input'
import { Textarea } from '@/components/ui/Textarea'
import { Select } from '@/components/ui/Select'
import { Button } from '@/components/ui/Button'
import { MarkdownEditor } from '@/components/editor/MarkdownEditor'
import { Plus, Trash2 } from 'lucide-react'

interface CustomFieldsRendererProps {
  fields: ManifestField[]
  values: Record<string, any>
  onChange: (key: string, value: any) => void
}

function TableFieldEditor({
  field,
  value,
  onChange,
}: {
  field: ManifestField
  value: any[][]
  onChange: (v: any[][]) => void
}) {
  const columns = field.columns ?? []
  const rows: any[][] = Array.isArray(value) ? value : []

  const addRow = () => {
    onChange([...rows, columns.map(() => '')])
  }

  const removeRow = (rowIdx: number) => {
    onChange(rows.filter((_, i) => i !== rowIdx))
  }

  const updateCell = (rowIdx: number, colIdx: number, val: string) => {
    const updated = rows.map((row, i) =>
      i === rowIdx ? row.map((cell, j) => (j === colIdx ? val : cell)) : row
    )
    onChange(updated)
  }

  return (
    <div className="w-full overflow-x-auto">
      <table className="w-full text-sm border-collapse">
        <thead>
          <tr className="bg-gray-50">
            {columns.map((col) => (
              <th key={col.id} className="border border-gray-200 px-3 py-2 text-left font-medium text-gray-700">
                {col.label}
              </th>
            ))}
            <th className="border border-gray-200 px-2 py-2 w-10" />
          </tr>
        </thead>
        <tbody>
          {rows.map((row, rowIdx) => (
            <tr key={rowIdx}>
              {columns.map((col, colIdx) => (
                <td key={col.id} className="border border-gray-200 px-2 py-1">
                  <input
                    type={col.type === 'number' ? 'number' : 'text'}
                    value={row[colIdx] ?? ''}
                    onChange={(e) => updateCell(rowIdx, colIdx, e.target.value)}
                    className="w-full px-2 py-1 text-sm border-0 focus:outline-none focus:ring-1 focus:ring-primary-500 rounded"
                  />
                </td>
              ))}
              <td className="border border-gray-200 px-2 py-1 text-center">
                <button
                  type="button"
                  onClick={() => removeRow(rowIdx)}
                  className="text-gray-400 hover:text-red-500"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      <Button type="button" variant="ghost" size="sm" onClick={addRow} className="mt-2">
        <Plus className="w-3.5 h-3.5" /> Add Row
      </Button>
    </div>
  )
}

export function CustomFieldsRenderer({ fields, values, onChange }: CustomFieldsRendererProps) {
  if (!fields || fields.length === 0) return null

  return (
    <div className="space-y-4">
      {fields.map((field) => {
        const val = values[field.id]

        if (field.type === 'text') {
          return (
            <Input
              key={field.id}
              label={field.label}
              required={field.required}
              value={val ?? ''}
              onChange={(e) => onChange(field.id, e.target.value)}
            />
          )
        }

        if (field.type === 'textarea') {
          return (
            <Textarea
              key={field.id}
              label={field.label}
              required={field.required}
              value={val ?? ''}
              onChange={(e) => onChange(field.id, e.target.value)}
            />
          )
        }

        if (field.type === 'number') {
          return (
            <Input
              key={field.id}
              type="number"
              label={field.label}
              required={field.required}
              value={val ?? ''}
              onChange={(e) => onChange(field.id, e.target.value)}
            />
          )
        }

        if (field.type === 'date') {
          return (
            <Input
              key={field.id}
              type="date"
              label={field.label}
              required={field.required}
              value={val ?? ''}
              onChange={(e) => onChange(field.id, e.target.value)}
            />
          )
        }

        if (field.type === 'select') {
          return (
            <Select
              key={field.id}
              label={field.label}
              required={field.required}
              value={val ?? ''}
              onChange={(e) => onChange(field.id, e.target.value)}
              options={(field.options ?? []).map((o) => ({ value: o, label: o }))}
              placeholder="Select..."
            />
          )
        }

        if (field.type === 'markdown') {
          return (
            <div key={field.id}>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                {field.label}
                {field.required && <span className="text-red-500 ml-1">*</span>}
              </label>
              <MarkdownEditor
                content={val ?? ''}
                onChange={(v) => onChange(field.id, v)}
              />
            </div>
          )
        }

        if (field.type === 'table') {
          return (
            <div key={field.id}>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                {field.label}
                {field.required && <span className="text-red-500 ml-1">*</span>}
              </label>
              <TableFieldEditor
                field={field}
                value={val ?? []}
                onChange={(v) => onChange(field.id, v)}
              />
            </div>
          )
        }

        return null
      })}
    </div>
  )
}
