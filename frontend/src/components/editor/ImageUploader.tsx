import { useRef } from 'react'
import { uploadAsset } from '@/api/assets'
import toast from 'react-hot-toast'
import { ImageIcon } from 'lucide-react'

interface ImageUploaderProps {
  onUpload: (url: string) => void
  className?: string
  findingId?: string
  projectId?: string
}

export function ImageUploader({ onUpload, className, findingId, projectId }: ImageUploaderProps) {
  const inputRef = useRef<HTMLInputElement>(null)

  const handleChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    if (!file.type.startsWith('image/')) {
      toast.error('Please select an image file')
      return
    }
    const toastId = toast.loading('Uploading image...')
    try {
      const res = await uploadAsset(file, { findingId, projectId })
      onUpload(res.data.url)
      toast.success('Image uploaded', { id: toastId })
    } catch {
      toast.error('Failed to upload image', { id: toastId })
    } finally {
      if (inputRef.current) inputRef.current.value = ''
    }
  }

  return (
    <>
      <input
        ref={inputRef}
        type="file"
        accept="image/*"
        className="hidden"
        onChange={handleChange}
      />
      <button
        type="button"
        onClick={() => inputRef.current?.click()}
        className={className}
        title="Insert image"
      >
        <ImageIcon className="w-4 h-4" />
      </button>
    </>
  )
}
