import { useState, useCallback } from 'react'
import { Modal } from '@/components/ui/Modal'
import { Button } from '@/components/ui/Button'
import { Textarea } from '@/components/ui/Textarea'
import { Alert } from '@/components/ui/Alert'
import { Spinner } from '@/components/ui/Spinner'
import { AIRequest, aiGenerateStream } from '@/api/ai'
import { Check, X } from 'lucide-react'

interface AIAssistDialogProps {
  open: boolean
  onClose: () => void
  selectedText: string
  fullContent: string
  fieldLabel?: string
  projectId?: string
  findingId?: string
  onAccept: (result: string) => void
}

type AIAction =
  | 'improve-writing'
  | 'suggest-impact'
  | 'suggest-remediation'
  | 'suggest-description'
  | 'custom'

const ACTIONS: { id: AIAction; label: string; endpoint: string }[] = [
  { id: 'improve-writing', label: 'Improve Writing', endpoint: '/ai/improve-writing' },
  { id: 'suggest-impact', label: 'Suggest Impact', endpoint: '/ai/suggest-impact' },
  { id: 'suggest-remediation', label: 'Suggest Remediation', endpoint: '/ai/suggest-remediation' },
  { id: 'suggest-description', label: 'Suggest Description', endpoint: '/ai/suggest-description' },
  { id: 'custom', label: 'Custom Instruction', endpoint: '/ai/generate' },
]

export function AIAssistDialog({
  open,
  onClose,
  selectedText,
  fullContent,
  fieldLabel,
  projectId,
  findingId,
  onAccept,
}: AIAssistDialogProps) {
  const [action, setAction] = useState<AIAction>('improve-writing')
  const [customInstruction, setCustomInstruction] = useState('')
  const [result, setResult] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [done, setDone] = useState(false)

  const contextText = selectedText || fullContent

  const run = useCallback(async () => {
    if (!contextText.trim()) {
      setError('No content to process. Write some content first.')
      return
    }
    setError('')
    setResult('')
    setDone(false)
    setLoading(true)

    const selectedAction = ACTIONS.find((a) => a.id === action)
    if (!selectedAction) return

    const request: AIRequest = {
      content: contextText,
      instruction: action === 'custom' ? customInstruction : undefined,
      field: fieldLabel,
      project_id: projectId,
      finding_id: findingId,
    }

    await aiGenerateStream(
      selectedAction.endpoint,
      request,
      (chunk) => {
        setResult((prev) => prev + chunk)
      },
      () => {
        setLoading(false)
        setDone(true)
      },
      (err) => {
        setLoading(false)
        setError(err.message || 'AI request failed')
      }
    )
  }, [action, contextText, customInstruction, fieldLabel, projectId, findingId])

  const handleAccept = () => {
    if (result) {
      onAccept(result)
    }
  }

  const handleClose = () => {
    setResult('')
    setError('')
    setDone(false)
    setLoading(false)
    onClose()
  }

  return (
    <Modal open={open} onClose={handleClose} title="AI Assist" size="xl">
      <div className="p-6 space-y-4">
        {/* Context */}
        {contextText && (
          <div>
            <p className="text-xs font-medium text-gray-500 mb-1">
              {selectedText ? 'Selected text:' : 'Full content (preview):'}
            </p>
            <div className="bg-gray-50 border border-gray-200 rounded-lg px-3 py-2 text-sm text-gray-700 max-h-24 overflow-y-auto">
              {contextText.slice(0, 300)}{contextText.length > 300 ? '…' : ''}
            </div>
          </div>
        )}

        {/* Action buttons */}
        <div>
          <p className="text-xs font-medium text-gray-500 mb-2">Action:</p>
          <div className="flex flex-wrap gap-2">
            {ACTIONS.map((a) => (
              <button
                key={a.id}
                type="button"
                onClick={() => setAction(a.id)}
                className={`px-3 py-1.5 text-xs rounded-lg font-medium transition-colors ${
                  action === a.id
                    ? 'bg-purple-600 text-white'
                    : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                }`}
              >
                {a.label}
              </button>
            ))}
          </div>
        </div>

        {/* Custom instruction */}
        {action === 'custom' && (
          <Textarea
            label="Custom instruction"
            placeholder="e.g. Rewrite this in a more formal tone..."
            value={customInstruction}
            onChange={(e) => setCustomInstruction(e.target.value)}
            rows={2}
          />
        )}

        {/* Run button */}
        {!loading && !done && (
          <Button onClick={run} className="w-full" variant="primary">
            ✦ Generate
          </Button>
        )}

        {/* Error */}
        {error && <Alert variant="error">{error}</Alert>}

        {/* Result streaming */}
        {(loading || result) && (
          <div>
            <div className="flex items-center gap-2 mb-1">
              <p className="text-xs font-medium text-gray-500">AI Response:</p>
              {loading && <Spinner size="sm" />}
            </div>
            <div className="bg-purple-50 border border-purple-200 rounded-lg px-3 py-2 text-sm text-gray-800 min-h-[80px] max-h-[300px] overflow-y-auto whitespace-pre-wrap">
              {result}
              {loading && <span className="animate-pulse">▊</span>}
            </div>
          </div>
        )}

        {/* Accept / Reject */}
        {done && result && (
          <div className="flex gap-3">
            <Button onClick={handleAccept} variant="primary" className="flex-1">
              <Check className="w-4 h-4" />
              Accept & Insert
            </Button>
            <Button onClick={() => { setResult(''); setDone(false) }} variant="secondary" className="flex-1">
              <X className="w-4 h-4" />
              Discard
            </Button>
            <Button onClick={run} variant="ghost">
              Regenerate
            </Button>
          </div>
        )}
      </div>
    </Modal>
  )
}
