export type TemplateFormat = 'docx' | 'pdf';

export interface ManifestField {
  id: string;
  label: string;
  type: 'text' | 'textarea' | 'number' | 'date' | 'select' | 'table' | 'markdown';
  required?: boolean;
  options?: string[];
  columns?: { id: string; label: string; type: string }[];
}

export interface TemplateManifest {
  name: string;
  description?: string;
  version: string;
  format: TemplateFormat;
  template_file: string;
  custom_project_fields: ManifestField[];
  custom_finding_fields: ManifestField[];
  severity_scheme?: { id: string; label: string; color: string }[];
}

export interface ReportTemplate {
  id: string;
  name: string;
  format: TemplateFormat;
  version: string;
  path: string;
  manifest: TemplateManifest;
  is_builtin: boolean;
  is_active: boolean;
  preview_image_path: string | null;
  created_at: string;
  updated_at: string;
}
