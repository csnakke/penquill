import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { DragDropContext, Droppable, Draggable, DropResult } from 'react-beautiful-dnd'
import { GripVertical, Edit2, Trash2, Plus } from 'lucide-react'
import { Finding } from '@/types/finding'
import { SeverityBadge } from './SeverityBadge'
import { Badge } from '@/components/ui/Badge'
import { Button } from '@/components/ui/Button'
import { cn } from '@/lib/utils'

interface FindingListProps {
  findings: Finding[]
  projectId: string
  onReorder: (reordered: Finding[]) => void
  onDelete: (findingId: string) => void
}

const statusVariant: Record<string, 'default' | 'success' | 'warning' | 'info' | 'danger'> = {
  vulnerable: 'danger',
  fixed: 'success',
}

export function FindingList({ findings, projectId, onReorder, onDelete }: FindingListProps) {
  const [items, setItems] = useState(findings)

  useEffect(() => {
    setItems(findings)
  }, [findings])

  const handleDragEnd = (result: DropResult) => {
    if (!result.destination) return
    const reordered = Array.from(items)
    const [removed] = reordered.splice(result.source.index, 1)
    reordered.splice(result.destination.index, 0, removed)
    const withIndex = reordered.map((f, i) => ({ ...f, order_index: i }))
    setItems(withIndex)
    onReorder(withIndex)
  }

  if (items.length === 0) {
    return (
      <div className="text-center py-16 text-gray-400">
        <p className="text-lg font-medium mb-2">No findings yet</p>
        <p className="text-sm mb-4">Add your first finding to get started.</p>
        <Link to={`/projects/${projectId}/findings/new`}>
          <Button size="sm">
            <Plus className="w-4 h-4" />
            Add Finding
          </Button>
        </Link>
      </div>
    )
  }

  return (
    <DragDropContext onDragEnd={handleDragEnd}>
      <Droppable droppableId="findings">
        {(provided) => (
          <div
            ref={provided.innerRef}
            {...provided.droppableProps}
            className="space-y-2"
          >
            {items.map((finding, index) => (
              <Draggable key={finding.id} draggableId={finding.id} index={index}>
                {(draggable, snapshot) => (
                  <div
                    ref={draggable.innerRef}
                    {...draggable.draggableProps}
                    className={cn(
                      'flex items-center gap-3 bg-white rounded-lg border border-gray-200 px-4 py-3 transition-shadow',
                      snapshot.isDragging && 'shadow-lg ring-2 ring-primary-500'
                    )}
                  >
                    {/* Drag handle */}
                    <div
                      {...draggable.dragHandleProps}
                      className="text-gray-300 hover:text-gray-500 cursor-grab active:cursor-grabbing"
                    >
                      <GripVertical className="w-4 h-4" />
                    </div>

                    {/* Severity */}
                    <SeverityBadge severity={finding.severity} />

                    {/* Title */}
                    <div className="flex-1 min-w-0">
                      <Link
                        to={`/projects/${projectId}/findings/${finding.id}`}
                        className="text-sm font-medium text-gray-900 hover:text-primary-500 truncate block"
                      >
                        {finding.title}
                      </Link>
                      {finding.affected_assets?.length > 0 && (
                        <p className="text-xs text-gray-400 mt-0.5 truncate">
                          {finding.affected_assets.join(', ')}
                        </p>
                      )}
                    </div>

                    {/* Status */}
                    <Badge variant={statusVariant[finding.status] ?? 'default'}>
                      {finding.status}
                    </Badge>

                    {/* CVSS Score */}
                    {finding.cvss_score != null && (
                      <span className="text-xs font-mono bg-gray-100 px-2 py-0.5 rounded text-gray-600">
                        {finding.cvss_score.toFixed(1)}
                      </span>
                    )}

                    {/* Actions */}
                    <div className="flex items-center gap-1">
                      <Link to={`/projects/${projectId}/findings/${finding.id}`}>
                        <button className="p-1.5 text-gray-400 hover:text-primary-500 rounded transition-colors">
                          <Edit2 className="w-4 h-4" />
                        </button>
                      </Link>
                      <button
                        onClick={() => onDelete(finding.id)}
                        className="p-1.5 text-gray-400 hover:text-red-500 rounded transition-colors"
                      >
                        <Trash2 className="w-4 h-4" />
                      </button>
                    </div>
                  </div>
                )}
              </Draggable>
            ))}
            {provided.placeholder}
          </div>
        )}
      </Droppable>
    </DragDropContext>
  )
}
