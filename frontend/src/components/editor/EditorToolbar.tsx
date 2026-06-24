import { Editor } from '@tiptap/react'
import {
  Bold,
  Italic,
  Underline,
  Heading1,
  Heading2,
  Heading3,
  List,
  ListOrdered,
  Code,
  Link2,
  Quote,
  Undo,
  Redo,
} from 'lucide-react'
import { ImageUploader } from './ImageUploader'
import { cn } from '@/lib/utils'

interface EditorToolbarProps {
  editor: Editor | null
  onAIAssist?: () => void
  showAI?: boolean
  allowImages?: boolean
  findingId?: string
  projectId?: string
}

function ToolbarButton({
  onClick,
  active,
  disabled,
  title,
  children,
}: {
  onClick: () => void
  active?: boolean
  disabled?: boolean
  title: string
  children: React.ReactNode
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      disabled={disabled}
      title={title}
      className={cn(
        'p-1.5 rounded text-sm transition-colors',
        active
          ? 'bg-primary-500 text-white'
          : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900',
        disabled && 'opacity-40 cursor-not-allowed'
      )}
    >
      {children}
    </button>
  )
}

export function EditorToolbar({ editor, onAIAssist, showAI = true, allowImages = true, findingId, projectId }: EditorToolbarProps) {
  if (!editor) return null

  const handleLink = () => {
    const url = window.prompt('Enter URL:')
    if (url) {
      editor.chain().focus().setLink({ href: url }).run()
    }
  }

  return (
    <div className="flex items-center flex-wrap gap-1 px-2 py-1.5 border-b border-gray-200 bg-gray-50 rounded-t-lg">
      {/* History */}
      <ToolbarButton onClick={() => editor.chain().focus().undo().run()} title="Undo" disabled={!editor.can().undo()}>
        <Undo className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton onClick={() => editor.chain().focus().redo().run()} title="Redo" disabled={!editor.can().redo()}>
        <Redo className="w-4 h-4" />
      </ToolbarButton>

      <div className="w-px h-4 bg-gray-300 mx-1" />

      {/* Headings */}
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleHeading({ level: 1 }).run()}
        active={editor.isActive('heading', { level: 1 })}
        title="Heading 1"
      >
        <Heading1 className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleHeading({ level: 2 }).run()}
        active={editor.isActive('heading', { level: 2 })}
        title="Heading 2"
      >
        <Heading2 className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleHeading({ level: 3 }).run()}
        active={editor.isActive('heading', { level: 3 })}
        title="Heading 3"
      >
        <Heading3 className="w-4 h-4" />
      </ToolbarButton>

      <div className="w-px h-4 bg-gray-300 mx-1" />

      {/* Inline formatting */}
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleBold().run()}
        active={editor.isActive('bold')}
        title="Bold"
      >
        <Bold className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleItalic().run()}
        active={editor.isActive('italic')}
        title="Italic"
      >
        <Italic className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleUnderline().run()}
        active={editor.isActive('underline')}
        title="Underline"
      >
        <Underline className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleCode().run()}
        active={editor.isActive('code')}
        title="Inline code"
      >
        <Code className="w-4 h-4" />
      </ToolbarButton>

      <div className="w-px h-4 bg-gray-300 mx-1" />

      {/* Lists */}
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleBulletList().run()}
        active={editor.isActive('bulletList')}
        title="Bullet list"
      >
        <List className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleOrderedList().run()}
        active={editor.isActive('orderedList')}
        title="Ordered list"
      >
        <ListOrdered className="w-4 h-4" />
      </ToolbarButton>
      <ToolbarButton
        onClick={() => editor.chain().focus().toggleCodeBlock().run()}
        active={editor.isActive('codeBlock')}
        title="Code block"
      >
        <Quote className="w-4 h-4" />
      </ToolbarButton>

      <div className="w-px h-4 bg-gray-300 mx-1" />

      {/* Link */}
      <ToolbarButton
        onClick={handleLink}
        active={editor.isActive('link')}
        title="Insert link"
      >
        <Link2 className="w-4 h-4" />
      </ToolbarButton>

      {/* Image upload — only in project findings, not in template library */}
      {allowImages && (
        <ImageUploader
          onUpload={(url) => editor.chain().focus().setImage({ src: url }).run()}
          findingId={findingId}
          projectId={projectId}
          className={cn(
            'p-1.5 rounded text-sm transition-colors',
            'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
          )}
        />
      )}

      {/* AI Assist */}
      {showAI && onAIAssist && (
        <>
          <div className="w-px h-4 bg-gray-300 mx-1" />
          <button
            type="button"
            onClick={onAIAssist}
            className="flex items-center gap-1.5 px-2.5 py-1 text-xs font-medium rounded bg-purple-100 text-purple-700 hover:bg-purple-200 transition-colors"
            title="AI Assist"
          >
            ✦ AI Assist
          </button>
        </>
      )}
    </div>
  )
}
