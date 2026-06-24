export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type FindingStatus = 'vulnerable' | 'fixed';

export interface Finding {
  id: string;
  project_id: string;
  template_id: string | null;
  title: string;
  severity: Severity;
  cvss_vector: string | null;
  cvss_score: number | null;
  cvss_version: string;
  description: string | null;
  impact: string | null;
  steps_to_reproduce: string | null;
  recommendation: string | null;
  references: string | null;
  affected_assets: string[];
  status: FindingStatus;
  order_index: number;
  custom_fields: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface FindingTemplate {
  id: string;
  title: string;
  severity: Severity;
  cvss_vector: string | null;
  cvss_score: number | null;
  cvss_version: string;
  description: string | null;
  impact: string | null;
  steps_to_reproduce: string | null;
  recommendation: string | null;
  references: string | null;
  affected_assets: string[] | null;
  status: string;
  tags: string[] | null;
  custom_fields: Record<string, any>;
  created_at: string;
  updated_at: string;
}
