export type ProjectStatus = 'draft' | 'in_progress' | 'review' | 'final';

export interface Project {
  id: string;
  name: string;
  client_name: string | null;
  start_date: string | null;
  end_date: string | null;
  status: ProjectStatus;
  scope: string | null;
  executive_summary: string | null;
  methodology: string | null;
  default_docx_template_id: string | null;
  default_pdf_template_id: string | null;
  custom_fields: Record<string, any>;
  findings_count: number;
  created_at: string;
  updated_at: string;
}

export interface Branding {
  id: string;
  project_id: string;
  logo_asset_id: string | null;
  primary_color: string;
  secondary_color: string;
  footer_text: string | null;
  classification: string | null;
  header_text: string | null;
  created_at: string;
  updated_at: string;
}
