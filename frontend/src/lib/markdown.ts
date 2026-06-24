/**
 * Minimal markdown utilities for the PenQuill.
 * TipTap stores content as HTML internally; these helpers
 * convert between plain markdown strings and TipTap-compatible HTML.
 */

/** Strip HTML tags for plain-text previews */
export function stripHtml(html: string): string {
  return html.replace(/<[^>]*>/g, '').trim()
}

/** Count words in a string */
export function wordCount(text: string): number {
  return text.trim().split(/\s+/).filter(Boolean).length
}

/** Truncate markdown/text for previews */
export function previewText(content: string | null | undefined, maxChars = 150): string {
  if (!content) return ''
  const plain = stripHtml(content)
  if (plain.length <= maxChars) return plain
  return plain.slice(0, maxChars).trim() + '…'
}

/** Convert a simple markdown string to basic HTML for TipTap initial content */
export function markdownToHtml(md: string): string {
  if (!md) return ''
  let html = md
    // Headers
    .replace(/^### (.+)$/gm, '<h3>$1</h3>')
    .replace(/^## (.+)$/gm, '<h2>$1</h2>')
    .replace(/^# (.+)$/gm, '<h1>$1</h1>')
    // Bold / italic
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/\*(.+?)\*/g, '<em>$1</em>')
    // Code blocks
    .replace(/```[\w]*\n([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
    // Inline code
    .replace(/`(.+?)`/g, '<code>$1</code>')
    // Unordered lists
    .replace(/^\s*[-*] (.+)$/gm, '<li>$1</li>')
    // Ordered lists
    .replace(/^\s*\d+\. (.+)$/gm, '<li>$1</li>')
    // Paragraphs (blank lines → p tags)
    .replace(/\n\n+/g, '</p><p>')

  return `<p>${html}</p>`
}

/** Extract plain text content from HTML */
export function htmlToPlainText(html: string): string {
  return html
    .replace(/<br\s*\/?>/gi, '\n')
    .replace(/<\/p>/gi, '\n')
    .replace(/<\/h[1-6]>/gi, '\n')
    .replace(/<\/li>/gi, '\n')
    .replace(/<[^>]*>/g, '')
    .trim()
}
