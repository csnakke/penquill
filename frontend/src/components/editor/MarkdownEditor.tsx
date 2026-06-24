import { useState } from 'react'
import { useEditor, EditorContent } from '@tiptap/react'
import StarterKit from '@tiptap/starter-kit'
import ImageExtension from '@tiptap/extension-image'
import LinkExtension from '@tiptap/extension-link'
import Placeholder from '@tiptap/extension-placeholder'
import TableExtension from '@tiptap/extension-table'
import TableRow from '@tiptap/extension-table-row'
import TableHeader from '@tiptap/extension-table-header'
import TableCell from '@tiptap/extension-table-cell'
import CodeBlock from '@tiptap/extension-code-block'
import Underline from '@tiptap/extension-underline'
import { EditorToolbar } from './EditorToolbar'
import { AIAssistDialog } from '@/components/ai/AIAssistDialog'
import { cn } from '@/lib/utils'

interface MarkdownEditorProps {
  content: string
  onChange: (html: string) => void
  placeholder?: string
  className?: string
  showAI?: boolean
  allowImages?: boolean
  fieldLabel?: string
  projectId?: string
  findingId?: string
}

export function MarkdownEditor({
  content,
  onChange,
  placeholder = 'Write here...',
  className,
  showAI = true,
  allowImages = true,
  fieldLabel,
  projectId,
  findingId,
}: MarkdownEditorProps) {
  const [aiOpen, setAiOpen] = useState(false)

  const editor = useEditor({
    extensions: [
      StarterKit.configure({ codeBlock: false }),
      Underline,
      ImageExtension,
      LinkExtension.configure({ openOnClick: false }),
      Placeholder.configure({ placeholder }),
      TableExtension.configure({ resizable: true }),
      TableRow,
      TableHeader,
      TableCell,
      CodeBlock,
    ],
    content: content || '',
    onUpdate: ({ editor }) => {
      onChange(editor.getHTML())
    },
  })

  const getSelectedText = () => {
    if (!editor) return ''
    const { from, to } = editor.state.selection
    return editor.state.doc.textBetween(from, to, ' ')
  }

  const getFullContent = () => {
    if (!editor) return ''
    return editor.getText()
  }

  const handleAIAccept = (result: string) => {
    if (!editor) return
    const { from, to } = editor.state.selection
    const hasSelection = from !== to
    if (hasSelection) {
      editor.chain().focus().deleteSelection().insertContent(result).run()
    } else {
      editor.chain().focus().insertContent(result).run()
    }
    setAiOpen(false)
  }

  return (
    <div className={cn('border border-gray-300 rounded-lg overflow-hidden', className)}>
      <EditorToolbar
        editor={editor}
        showAI={showAI}
        allowImages={allowImages}
        onAIAssist={() => setAiOpen(true)}
        findingId={findingId}
        projectId={projectId}
      />
      <EditorContent
        editor={editor}
        className="min-h-[140px] text-sm text-gray-900"
      />

      {aiOpen && (
        <AIAssistDialog
          open={aiOpen}
          onClose={() => setAiOpen(false)}
          selectedText={getSelectedText()}
          fullContent={getFullContent()}
          fieldLabel={fieldLabel}
          projectId={projectId}
          findingId={findingId}
          onAccept={handleAIAccept}
        />
      )}
    </div>
  )
}
