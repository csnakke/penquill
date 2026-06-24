import { useEffect } from 'react'
import { useForm, Controller } from 'react-hook-form'
import { useQuery, useMutation } from '@tanstack/react-query'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import toast from 'react-hot-toast'
import { Bot, KeyRound } from 'lucide-react'
import { apiClient } from '@/api/client'
import { useSettingsStore } from '@/stores/settings'
import { Card } from '@/components/ui/Card'
import { Button } from '@/components/ui/Button'
import { Input } from '@/components/ui/Input'
import { Select } from '@/components/ui/Select'
import { FullPageSpinner } from '@/components/ui/Spinner'
import { Alert } from '@/components/ui/Alert'

const schema = z.object({
  ai_provider: z.enum(['claude', 'openai']),
  ai_model_claude: z.string().min(1, 'Required'),
  ai_model_openai: z.string().min(1, 'Required'),
})

type FormValues = z.infer<typeof schema>

const CLAUDE_MODELS = [
  { value: 'claude-sonnet-4-6', label: 'Claude Sonnet 4.6 (Recommended)' },
  { value: 'claude-opus-4-7', label: 'Claude Opus 4.7' },
  { value: 'claude-haiku-4-5-20251001', label: 'Claude Haiku 4.5' },
]

const OPENAI_MODELS = [
  { value: 'gpt-4o', label: 'GPT-4o' },
  { value: 'gpt-4o-mini', label: 'GPT-4o Mini' },
  { value: 'gpt-4-turbo', label: 'GPT-4 Turbo' },
]

const AI_PROVIDER_OPTIONS = [
  { value: 'claude', label: 'Anthropic Claude' },
  { value: 'openai', label: 'OpenAI' },
]

export default function Settings() {
  const { setSettings } = useSettingsStore()

  const { data, isLoading, error } = useQuery({
    queryKey: ['app-settings'],
    queryFn: () => apiClient.get<FormValues>('/settings'),
  })

  const { register, handleSubmit, control, reset, watch, formState: { errors, isSubmitting } } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: {
      ai_provider: 'claude',
      ai_model_claude: 'claude-sonnet-4-6',
      ai_model_openai: 'gpt-4o',
    },
  })

  const watchProvider = watch('ai_provider')

  useEffect(() => {
    if (data?.data) {
      reset(data.data)
    }
  }, [data, reset])

  const saveMutation = useMutation({
    mutationFn: (values: FormValues) => apiClient.patch<FormValues>('/settings', values),
    onSuccess: (res) => {
      setSettings(res.data)
      toast.success('Settings saved')
    },
    onError: (err: any) => {
      toast.error(err?.response?.data?.detail ?? 'Failed to save settings')
    },
  })

  if (isLoading) return <FullPageSpinner />

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-gray-900">Settings</h2>
        <p className="text-sm text-gray-500">Configure AI provider and application behaviour</p>
      </div>

      {error && (
        <Alert variant="error">Failed to load settings. Please refresh.</Alert>
      )}

      <form onSubmit={handleSubmit((v) => saveMutation.mutate(v))} className="space-y-6">
        {/* AI Provider */}
        <Card>
          <div className="flex items-center gap-2 mb-4">
            <Bot className="w-5 h-5 text-primary-500" />
            <h3 className="font-semibold text-gray-900">AI Provider</h3>
          </div>

          <div className="space-y-4">
            <Controller
              name="ai_provider"
              control={control}
              render={({ field }) => (
                <Select
                  label="Active Provider"
                  options={AI_PROVIDER_OPTIONS}
                  {...field}
                />
              )}
            />

            {watchProvider === 'claude' ? (
              <Controller
                name="ai_model_claude"
                control={control}
                render={({ field }) => (
                  <Select
                    label="Claude Model"
                    options={CLAUDE_MODELS}
                    error={errors.ai_model_claude?.message}
                    {...field}
                  />
                )}
              />
            ) : (
              <Controller
                name="ai_model_openai"
                control={control}
                render={({ field }) => (
                  <Select
                    label="OpenAI Model"
                    options={OPENAI_MODELS}
                    error={errors.ai_model_openai?.message}
                    {...field}
                  />
                )}
              />
            )}

            <Alert variant="info">
              API keys are configured via environment variables (
              <code className="text-xs">ANTHROPIC_API_KEY</code> /{' '}
              <code className="text-xs">OPENAI_API_KEY</code>). They are never stored
              in the database.
            </Alert>
          </div>
        </Card>

        {/* Security note */}
        <Card>
          <div className="flex items-center gap-2 mb-3">
            <KeyRound className="w-5 h-5 text-primary-500" />
            <h3 className="font-semibold text-gray-900">Account</h3>
          </div>
          <p className="text-sm text-gray-500">
            To change your password, update the{' '}
            <code className="text-xs bg-gray-100 px-1 py-0.5 rounded">ADMIN_PASSWORD</code> environment
            variable and restart the backend container. Multi-user management is not available in v1.
          </p>
        </Card>

        <div className="flex justify-end">
          <Button type="submit" loading={isSubmitting || saveMutation.isPending}>
            Save Settings
          </Button>
        </div>
      </form>
    </div>
  )
}
