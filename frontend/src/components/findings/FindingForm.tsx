import { useState, KeyboardEvent } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Finding, Severity, FindingStatus } from '@/types/finding'
import { ManifestField } from '@/types/template'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { Button } from '@/components/ui/Button'
import { MarkdownEditor } from '@/components/editor/MarkdownEditor'
import { CVSSCalculator } from '@/components/cvss/CVSSCalculator'
import { CustomFieldsRenderer } from './CustomFieldsRenderer'
import { X, ChevronDown, ChevronUp } from 'lucide-react'
import { cn } from '@/lib/utils'

const schema = z.object({
  title: z.string().min(1, 'Title is required'),
  severity: z.enum(['critical', 'high', 'medium', 'low', 'info']),
  status: z.enum(['vulnerable', 'fixed']),
  cvss_vector: z.string().nullable().optional(),
  cvss_score: z.number().nullable().optional(),
  cvss_version: z.string().default('3.1'),
  description: z.string().nullable().optional(),
  impact: z.string().nullable().optional(),
  steps_to_reproduce: z.string().nullable().optional(),
  recommendation: z.string().nullable().optional(),
  references: z.string().nullable().optional(),
  affected_assets: z.array(z.string()).default([]),
})

type FormValues = z.infer<typeof schema>

interface FindingFormProps {
  finding?: Finding
  customFields?: ManifestField[]
  projectId: string
  onSubmit: (data: Partial<Finding>) => Promise<void>
  isSaving?: boolean
}

const SEVERITY_OPTIONS = [
  { value: 'critical', label: 'Critical' },
  { value: 'high', label: 'High' },
  { value: 'medium', label: 'Medium' },
  { value: 'low', label: 'Low' },
  { value: 'info', label: 'Info' },
]

const STATUS_OPTIONS = [
  { value: 'vulnerable', label: 'Vulnerable' },
  { value: 'fixed', label: 'Fixed' },
]

export function FindingForm({ finding, customFields, projectId, onSubmit, isSaving }: FindingFormProps) {
  const [cvssOpen, setCvssOpen] = useState(false)
  const [assets, setAssets] = useState<string[]>(finding?.affected_assets ?? [])
  const [assetInput, setAssetInput] = useState('')
  const [customValues, setCustomValues] = useState<Record<string, any>>(finding?.custom_fields ?? {})

  const {
    register,
    handleSubmit,
    control,
    setValue,
    watch,
    formState: { errors },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      title: finding?.title ?? '',
      severity: (finding?.severity as Severity) ?? 'medium',
      status: (finding?.status as FindingStatus) ?? 'vulnerable',
      cvss_vector: finding?.cvss_vector ?? null,
      cvss_score: finding?.cvss_score ?? null,
      cvss_version: finding?.cvss_version ?? '3.1',
      description: finding?.description ?? '',
      impact: finding?.impact ?? '',
      steps_to_reproduce: finding?.steps_to_reproduce ?? '',
      recommendation: finding?.recommendation ?? '',
      references: finding?.references ?? '',
      affected_assets: finding?.affected_assets ?? [],
    },
  })

  const cvssVector = watch('cvss_vector')
  const cvssScore = watch('cvss_score')

  const handleAssetKeyDown = (e: KeyboardEvent<HTMLInputElement>) => {
    if ((e.key === 'Enter' || e.key === ',') && assetInput.trim()) {
      e.preventDefault()
      const val = assetInput.trim().replace(/,$/, '')
      if (val && !assets.includes(val)) {
        setAssets((prev) => [...prev, val])
      }
      setAssetInput('')
    }
    if (e.key === 'Backspace' && !assetInput && assets.length > 0) {
      setAssets((prev) => prev.slice(0, -1))
    }
  }

  const removeAsset = (asset: string) => {
    setAssets((prev) => prev.filter((a) => a !== asset))
  }

  const handleCVSSApply = (vector: string, score: number) => {
    setValue('cvss_vector', vector)
    setValue('cvss_score', score)
    setCvssOpen(false)
  }

  const onFormSubmit = async (values: FormValues) => {
    await onSubmit({
      ...values,
      affected_assets: assets,
      custom_fields: customValues,
    })
  }

  return (
    <form onSubmit={handleSubmit(onFormSubmit)} className="space-y-6">
      {/* Basic fields */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="sm:col-span-3">
          <Input
            label="Title"
            required
            error={errors.title?.message}
            {...register('title')}
          />
        </div>
        <Controller
          name="severity"
          control={control}
          render={({ field }) => (
            <Select
              label="Severity"
              required
              options={SEVERITY_OPTIONS}
              error={errors.severity?.message}
              {...field}
            />
          )}
        />
        <Controller
          name="status"
          control={control}
          render={({ field }) => (
            <Select
              label="Status"
              options={STATUS_OPTIONS}
              {...field}
            />
          )}
        />
      </div>

      {/* CVSS Section */}
      <div className="border border-gray-200 rounded-xl overflow-hidden">
        <button
          type="button"
          onClick={() => setCvssOpen(!cvssOpen)}
          className="w-full flex items-center justify-between px-4 py-3 bg-gray-50 hover:bg-gray-100 transition-colors text-sm font-medium text-gray-700"
        >
          <span>
            CVSS v3.1 Calculator
            {cvssScore != null && (
              <span className="ml-2 text-gray-500 font-normal">
                Score: {cvssScore.toFixed(1)}
              </span>
            )}
          </span>
          {cvssOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
        </button>
        {cvssOpen && (
          <div className="p-4">
            <CVSSCalculator
              initialVector={cvssVector}
              onApply={handleCVSSApply}
            />
          </div>
        )}
      </div>

      {/* Affected Assets */}
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Affected Assets</label>
        <div className={cn(
          'flex flex-wrap gap-2 p-2 border border-gray-300 rounded-lg min-h-[44px]',
          'focus-within:ring-2 focus-within:ring-primary-500 focus-within:border-transparent'
        )}>
          {assets.map((asset) => (
            <span
              key={asset}
              className="inline-flex items-center gap-1 bg-blue-100 text-blue-700 text-sm px-2 py-0.5 rounded-full"
            >
              {asset}
              <button type="button" onClick={() => removeAsset(asset)} className="hover:text-blue-900">
                <X className="w-3 h-3" />
              </button>
            </span>
          ))}
          <input
            type="text"
            value={assetInput}
            onChange={(e) => setAssetInput(e.target.value)}
            onKeyDown={handleAssetKeyDown}
            placeholder={assets.length === 0 ? 'Type an asset and press Enter...' : ''}
            className="flex-1 min-w-[120px] text-sm outline-none bg-transparent px-1"
          />
        </div>
        <p className="text-xs text-gray-400 mt-1">Press Enter or comma to add each asset.</p>
      </div>

      {/* Markdown fields */}
      {(
        [
          { name: 'description', label: 'Description' },
          { name: 'impact', label: 'Impact' },
          { name: 'steps_to_reproduce', label: 'Steps to Reproduce' },
          { name: 'recommendation', label: 'Recommendation' },
          { name: 'references', label: 'References' },
        ] as const
      ).map(({ name, label }) => (
        <div key={name}>
          <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
          <Controller
            name={name}
            control={control}
            render={({ field }) => (
              <MarkdownEditor
                content={field.value ?? ''}
                onChange={field.onChange}
                placeholder={`Enter ${label.toLowerCase()}...`}
                fieldLabel={label}
                projectId={projectId}
              />
            )}
          />
        </div>
      ))}

      {/* Custom fields */}
      {customFields && customFields.length > 0 && (
        <div>
          <h3 className="text-sm font-semibold text-gray-600 uppercase tracking-wide mb-3">
            Custom Fields
          </h3>
          <CustomFieldsRenderer
            fields={customFields}
            values={customValues}
            onChange={(key, val) => setCustomValues((prev) => ({ ...prev, [key]: val }))}
          />
        </div>
      )}

      {/* Submit */}
      <div className="flex justify-end pt-4 border-t border-gray-200">
        <Button type="submit" loading={isSaving} size="lg">
          {finding ? 'Update Finding' : 'Create Finding'}
        </Button>
      </div>
    </form>
  )
}
