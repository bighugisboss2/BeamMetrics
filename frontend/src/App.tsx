import { useState } from 'react'
import Agent1 from './pages/Agent1'
import Agent2 from './pages/Agent2'

export default function App() {
  const [tab, setTab] = useState<'agent1' | 'agent2'>('agent1')

  return (
    <div className="min-h-screen">
      <header className="border-b border-white/10 bg-brand-black">
        <div className="max-w-6xl mx-auto px-4 py-4 flex items-center justify-between">
          <h1 className="text-2xl font-semibold text-brand-gold">Agente Técnico</h1>
          <nav className="space-x-3">
            <button className={`px-3 py-1 rounded ${tab==='agent1'?'bg-brand-gold text-black':'bg-graphite text-white'}`} onClick={()=>setTab('agent1')}>Agent 1</button>
            <button className={`px-3 py-1 rounded ${tab==='agent2'?'bg-brand-gold text-black':'bg-graphite text-white'}`} onClick={()=>setTab('agent2')}>Agent 2</button>
          </nav>
        </div>
      </header>
      <main className="max-w-6xl mx-auto px-4 py-6">
        {tab === 'agent1' ? <Agent1 /> : <Agent2 />}
      </main>
    </div>
  )
} 