import { create } from 'zustand';
import { persist } from 'zustand/middleware';

export type AIProvider = 'claude' | 'openai';

interface AppSettings {
  ai_provider: AIProvider;
  ai_model_claude: string;
  ai_model_openai: string;
}

interface SettingsStore extends AppSettings {
  setAIProvider: (provider: AIProvider) => void;
  setAIModelClaude: (model: string) => void;
  setAIModelOpenAI: (model: string) => void;
  setSettings: (settings: Partial<AppSettings>) => void;
}

export const useSettingsStore = create<SettingsStore>()(
  persist(
    (set) => ({
      ai_provider: 'claude',
      ai_model_claude: 'claude-3-5-sonnet-20241022',
      ai_model_openai: 'gpt-4o',

      setAIProvider: (provider) => set({ ai_provider: provider }),
      setAIModelClaude: (model) => set({ ai_model_claude: model }),
      setAIModelOpenAI: (model) => set({ ai_model_openai: model }),
      setSettings: (settings) => set(settings),
    }),
    {
      name: 'app-settings',
    }
  )
);
