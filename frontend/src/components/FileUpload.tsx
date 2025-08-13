import React, { useRef } from 'react'

interface Props {
  multiple?: boolean
  directory?: boolean
  onFiles: (files: FileList) => void
}

export default function FileUpload({ multiple = true, directory = false, onFiles }: Props) {
  const inputRef = useRef<HTMLInputElement | null>(null)

  return (
    <div className="border-2 border-dashed border-white/20 rounded p-6 text-center bg-graphite">
      <p className="mb-3 text-white/70">Drop files here or</p>
      <button
        className="px-4 py-2 rounded bg-brand-gold text-black font-medium hover:bg-brand-goldLight"
        onClick={() => inputRef.current?.click()}
      >
        Browse
      </button>
      <input
        ref={inputRef}
        type="file"
        className="hidden"
        multiple={multiple}
        // @ts-ignore: webkitdirectory is non-standard but supported in Chromium
        webkitdirectory={directory ? 'true' : undefined}
        onChange={(e: React.ChangeEvent<HTMLInputElement>) => e.target.files && onFiles(e.target.files)}
      />
    </div>
  )
} 