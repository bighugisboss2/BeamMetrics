import { useState } from 'react'
import api from '../lib/api'
import FileUpload from '../components/FileUpload'
import { GraphViz } from '../components/Visualization'

export default function Agent1() {
  const [files, setFiles] = useState<FileList | null>(null)
  const [fileIds, setFileIds] = useState<string[]>([])
  const [summaryType, setSummaryType] = useState('full')
  const [summary, setSummary] = useState<any>(null)
  const [loadingUpload, setLoadingUpload] = useState(false)
  const [loadingProcess, setLoadingProcess] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleUpload = async () => {
    try {
      setError(null)
      setSummary(null)
      setLoadingUpload(true)
      if (!files || files.length === 0) throw new Error('Selecione ficheiros primeiro.')
      const form = new FormData()
      Array.from(files).forEach((f: File) => form.append('files', f as Blob))
      form.append('summary_type', summaryType)
      const res = await api.post('/api/agent1/upload', form, { headers: { 'Content-Type': 'multipart/form-data' }})
      setFileIds(res.data.file_ids)
    } catch (e: any) {
      setError(e?.message || 'Falha no upload')
    } finally {
      setLoadingUpload(false)
    }
  }

  const handleProcess = async () => {
    try {
      setError(null)
      setLoadingProcess(true)
      if (fileIds.length === 0) throw new Error('Faça upload antes de processar.')
      const res = await api.post('/api/agent1/process', {
        file_ids: fileIds,
        summary_type: summaryType,
      })
      setSummary(res.data)
    } catch (e: any) {
      const detail = e?.response?.data?.detail
      setError(detail || e?.message || 'Falha ao processar')
      console.error('agent1/process error', e?.response?.data || e)
    } finally {
      setLoadingProcess(false)
    }
  }

  const handleExport = async () => {
    if (!summary) return
    const url = `${api.defaults.baseURL}/api/agent1/export?summary_id=${summary.summary_id}`
    const a = document.createElement('a')
    a.href = url!
    a.download = `${summary.summary_id}.docx`
    a.click()
  }

  return (
    <div className="space-y-6">
      <div className="grid md:grid-cols-3 gap-4">
        <div className="md:col-span-2 space-y-3">
          <FileUpload onFiles={setFiles} />
          <div className="flex items-center gap-3">
            <select className="border border-white/30 rounded px-2 py-1 bg-white text-black focus:outline-none focus:ring-2 focus:ring-brand-gold" value={summaryType} onChange={e=>setSummaryType(e.target.value)}>
              <option value="materials">Materials Only</option>
              <option value="materials_with_suppliers">Materials + Suppliers</option>
              <option value="methods">Methods</option>
              <option value="full">Full Summary</option>
            </select>
            <button className="px-3 py-1 rounded bg-brand-gold text-black disabled:opacity-50" disabled={loadingUpload} onClick={handleUpload}>{loadingUpload? 'Uploading…' : 'Upload'}</button>
            <button className="px-3 py-1 rounded bg-brand-gold text-black disabled:opacity-50" disabled={loadingProcess || fileIds.length===0} onClick={handleProcess}>{loadingProcess? 'Processing…' : 'Process'}</button>
            <span className="text-xs text-white/60">(Keep PDFs under ~15–20 pages for faster results)</span>
            <button className="px-3 py-1 rounded bg-brand-gold text-black disabled:opacity-50" disabled={!summary} onClick={handleExport}>Export DOCX</button>
          </div>
          {error && <div className="text-red-400 text-sm">{error}</div>}
        </div>
      </div>

      {summary && (
        <div className="grid md:grid-cols-2 gap-6">
          <div className="card p-4">
            <h2 className="font-semibold mb-2">Summary</h2>
            <pre className="whitespace-pre-wrap text-sm">{summary.summary_text}</pre>
          </div>
          <div className="card p-4">
            <h2 className="font-semibold mb-2">Visualization</h2>
            <GraphViz data={summary.visualization.graph} />
          </div>
        </div>
      )}
    </div>
  )
} 