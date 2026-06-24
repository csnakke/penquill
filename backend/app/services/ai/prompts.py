"""Prompt templates for AI-assisted penetration test report writing."""

IMPROVE_TEXT = """You are a professional cybersecurity report writer. Improve the following text according to the instruction.

Instruction: {instruction}

Text to improve:
{text}

Return only the improved text, no preamble or explanation."""


SUGGEST_DESCRIPTION = """You are a professional penetration tester writing a security finding report.

Generate a clear, technical description for the following finding:
- Title: {title}
- Severity: {severity}
- Affected assets: {affected_assets}

The description should explain what the vulnerability is, how it was discovered, and its technical nature.
Write in a professional, objective tone. Return only the description text."""


SUGGEST_IMPACT = """You are a professional penetration tester writing a security finding report.

Generate a business and technical impact analysis for the following finding:
- Title: {title}
- Severity: {severity}
- Description: {description}

Explain what could happen if this vulnerability is exploited, covering confidentiality, integrity, and availability impacts as relevant.
Write in a professional tone. Return only the impact text."""


SUGGEST_REMEDIATION = """You are a professional penetration tester writing a security finding report.

Generate clear, actionable remediation recommendations for the following finding:
- Title: {title}
- Severity: {severity}
- Description: {description}

Provide specific, prioritized steps to remediate the vulnerability. Include any relevant best practices or standards references.
Return only the recommendation text."""


EXEC_SUMMARY = """You are a professional penetration tester writing an executive summary for a security assessment report.

Project: {project_name}
Client: {client_name}

Findings identified during the assessment:
{findings_summary}

Write a concise executive summary (3-5 paragraphs) that:
1. Summarizes the scope and purpose of the assessment
2. Highlights the overall security posture
3. Summarizes key findings and their business risk
4. Provides high-level recommendations

Write for a non-technical executive audience. Return only the executive summary text."""


REWRITE = """You are a professional cybersecurity report writer.

Rewrite the following text for the specified audience, maintaining all technical accuracy while adjusting tone and complexity appropriately.

Audience: {audience}

Original text:
{text}

Return only the rewritten text, no preamble or explanation."""
