import { useState, useRef, DragEvent } from 'react'
import { Upload, FileArchive, CheckCircle, AlertCircle } from 'lucide-react'
import { uploadReportTemplate } from '@/api/report-templates'
import { ReportTemplate } from '@/types/template'
import { cn } from '@/lib/utils'
import { Alert } from '@/components/ui/Alert'
import { Spinner } from '@/components/ui/Spinner'

interface TemplateUploaderProps {
  onSuccess: (template: ReportTemplate) => void
}

type UploadState = 'idle' | 'uploading' | 'success' | 'error'

export function TemplateUploader({ onSuccess }: TemplateUploaderProps) {
  const [state, setState] = useState<UploadState>('idle')
  const [progress, setProgress] = useState(0)
  const [message, setMessage] = useState('')
  const [errors, setErrors] = useState<string[]>([])
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef<HTMLInputElement>(null)

  const handleFile = async (file: File) => {
    if (!file.name.endsWith('.zip')) {
      setState('error')
      setMessage('Only .zip files are accepted. Please package your template as a .zip archive.')
      return
    }

    setState('uploading')
    setProgress(0)
    setMessage('')

    try {
      const res = await uploadReportTemplate(file, (p) => setProgress(p))
      setState('success')
      setMessage(`Template "${res.data.name}" uploaded successfully.`)
      onSuccess(res.data)
    } catch (err: any) {
      setState('error')
      const detail = err?.response?.data?.detail
      if (detail && typeof detail === 'object') {
        setMessage(detail.message ?? 'Upload failed. Check the template format.')
        setErrors(Array.isArray(detail.errors) ? detail.errors : [])
      } else {
        setMessage(typeof detail === 'string' ? detail : 'Upload failed. Check the template format.')
        setErrors([])
      }
    }
  }

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    setDragging(false)
    const file = e.dataTransfer.files[0]
    if (file) handleFile(file)
  }

  const handleDragOver = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault()
    setDragging(true)
  }

  const handleDragLeave = () => setDragging(false)

  const reset = () => {
    setState('idle')
    setProgress(0)
    setMessage('')
    setErrors([])
    if (inputRef.current) inputRef.current.value = ''
  }

  return (
    <div className="space-y-4">
      {/* Drop zone */}
      <div
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onClick={() => state === 'idle' && inputRef.current?.click()}
        className={cn(
          'border-2 border-dashed rounded-xl p-10 text-center transition-colors cursor-pointer',
          dragging ? 'border-primary-500 bg-blue-50' : 'border-gray-300 hover:border-gray-400 bg-gray-50',
          state === 'uploading' && 'cursor-wait opacity-70',
          state === 'success' && 'border-green-400 bg-green-50',
          state === 'error' && 'border-red-400 bg-red-50'
        )}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".zip"
          className="hidden"
          onChange={(e) => {
            const file = e.target.files?.[0]
            if (file) handleFile(file)
          }}
        />

        {state === 'idle' && (
          <div className="flex flex-col items-center gap-3 text-gray-500">
            <Upload className="w-10 h-10 text-gray-400" />
            <div>
              <p className="font-semibold text-gray-700">Drop a .zip template here</p>
              <p className="text-sm">or click to browse files</p>
            </div>
            <p className="text-xs text-gray-400">
              The archive must contain a manifest.yaml and the template file.
            </p>
          </div>
        )}

        {state === 'uploading' && (
          <div className="flex flex-col items-center gap-3">
            <Spinner size="lg" />
            <div>
              <p className="font-medium text-gray-700">Uploading template...</p>
              <div className="w-48 bg-gray-200 rounded-full h-2 mt-2 mx-auto">
                <div
                  className="bg-primary-500 h-2 rounded-full transition-all"
                  style={{ width: `${progress}%` }}
                />
              </div>
              <p className="text-sm text-gray-500 mt-1">{progress}%</p>
            </div>
          </div>
        )}

        {state === 'success' && (
          <div className="flex flex-col items-center gap-2 text-green-700">
            <CheckCircle className="w-10 h-10" />
            <p className="font-semibold">Upload successful!</p>
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); reset() }}
              className="text-sm underline text-green-600 hover:text-green-800"
            >
              Upload another
            </button>
          </div>
        )}

        {state === 'error' && (
          <div className="flex flex-col items-center gap-2 text-red-700">
            <AlertCircle className="w-10 h-10" />
            <p className="font-semibold">Upload failed</p>
            <button
              type="button"
              onClick={(e) => { e.stopPropagation(); reset() }}
              className="text-sm underline text-red-600 hover:text-red-800"
            >
              Try again
            </button>
          </div>
        )}
      </div>

      {/* Message */}
      {message && state === 'error' && (
        <Alert variant="error">
          <p className="font-medium">{message}</p>
          {errors.length > 0 && (
            <ul className="mt-2 space-y-1 text-sm list-disc list-inside">
              {errors.map((e, i) => <li key={i}>{e}</li>)}
            </ul>
          )}
        </Alert>
      )}
      {message && state === 'success' && (
        <Alert variant="success">{message}</Alert>
      )}

      {/* File icon hint */}
      {state === 'idle' && (
        <div className="flex items-center gap-2 text-xs text-gray-400">
          <FileArchive className="w-4 h-4" />
          <span>Accepted format: ZIP archive containing manifest.yaml + template file</span>
        </div>
      )}
    </div>
  )
}
