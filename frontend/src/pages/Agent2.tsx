import { useState } from 'react'
import api from '../lib/api'
import FileUpload from '../components/FileUpload'
import { TreeViz } from '../components/Visualization'

const defaultStructure = {
  "Contracts": {},
  "Specifications": {},
  "Drawings": {},
  "Schedules": {},
  "Addenda": {},
  "Misc": {}
}

export default function Agent2() {
  const [files, setFiles] = useState<FileList | null>(null)
  const [fileIds, setFileIds] = useState<string[]>([])
  const [structure, setStructure] = useState<any>(defaultStructure)
  const [org, setOrg] = useState<any>(null)
  const [loadingUpload, setLoadingUpload] = useState(false)
  const [loadingOrganize, setLoadingOrganize] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleUpload = async () => {
    try {
      setError(null)
      setOrg(null)
      setLoadingUpload(true)
      if (!files || files.length === 0) throw new Error('Selecione uma pasta/ficheiros primeiro.')
      const form = new FormData()
      Array.from(files).forEach((f: File) => form.append('files', f as Blob))
      const res = await api.post('/api/agent2/upload', form, { headers: { 'Content-Type': 'multipart/form-data' }})
      setFileIds(res.data.file_ids)
    } catch (e: any) {
      setError(e?.message || 'Falha no upload')
    } finally {
      setLoadingUpload(false)
    }
  }

  const handleOrganize = async () => {
    try {
      setError(null)
      setLoadingOrganize(true)
      if (fileIds.length === 0) throw new Error('Faça upload antes de organizar.')
      const res = await api.post('/api/agent2/organize', {
        file_ids: fileIds,
        structure_model: structure,
      })
      setOrg(res.data)
    } catch (e: any) {
      setError(e?.message || 'Falha na organização')
    } finally {
      setLoadingOrganize(false)
    }
  }

  const handleExport = async () => {
    if (!org) return
    const url = `${api.defaults.baseURL}/api/agent2/export?organization_id=${org.organization_id}`
    const a = document.createElement('a')
    a.href = url!
    a.download = `${org.organization_id}.zip`
    a.click()
  }

  return (
    <div className="space-y-6">
      <div className="grid md:grid-cols-3 gap-4">
        <div className="md:col-span-2 space-y-3">
          <FileUpload onFiles={setFiles} directory />
          <div className="flex items-center gap-3">
            <button className="px-3 py-1 rounded bg-brand-gold text-black disabled:opacity-50" disabled={loadingUpload} onClick={handleUpload}>{loadingUpload? 'Uploading…' : 'Upload Folder'}</button>
            <button className="px-3 py-1 rounded bg-brand-gold text-black disabled:opacity-50" disabled={loadingOrganize || fileIds.length===0} onClick={handleOrganize}>{loadingOrganize? 'Organizing…' : 'Organize'}</button>
            <button className="px-3 py-1 rounded bg-brand-gold text-black disabled:opacity-50" disabled={!org} onClick={handleExport}>Export ZIP</button>
          </div>
          {error && <div className="text-red-400 text-sm">{error}</div>}
        </div>
        <div className="card p-3">
          <h3 className="font-medium mb-2 text-brand-gold">Structure Model</h3>
          <textarea className="w-full h-48 border rounded p-2 text-sm text-gray-900" value={JSON.stringify(structure, null, 2)} onChange={e=>{
            try { setStructure(JSON.parse(e.target.value)) } catch {}
          }} />
        </div>
      </div>

      {org && (
        <div className="grid md:grid-cols-2 gap-6">
          <div className="card p-4">
            <h2 className="font-semibold mb-2">Visualization</h2>
            <TreeViz data={org.visualization.tree} />
          </div>
          <div className="card p-4">
            <h2 className="font-semibold mb-2">Mapping</h2>
            <ul className="text-sm list-disc pl-5 text-gray-900">
              {org.mapping.map((m: any) => (
                <li key={m.file_id}><strong>{m.original_name}</strong> → {m.path_in_structure}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  )
} 