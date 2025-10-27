import React, { useState } from 'react'

export default function App() {
  const [q, setQ] = useState('Show connections between OrgX and PersonY in 2024')
  const [ans, setAns] = useState<string>('')
  const [cits, setCits] = useState<any[]>([])
  const [loading, setLoading] = useState(false)

  async function ask() {
    setLoading(true)
    try {
      const res = await fetch('http://localhost:8080/ask', {
        method: 'POST',
        headers: {'Content-Type':'application/json'},
        body: JSON.stringify({query: q})
      })
      const data = await res.json()
      setAns(data.answer || '')
      setCits(data.citations || [])
    } catch (e) {
      setAns('Error: '+ String(e))
      setCits([])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div style={{fontFamily:'system-ui, -apple-system, Segoe UI, Roboto, Arial', padding: 24}}>
      <h1>SentinelGraph Console</h1>
      <div style={{display:'flex', gap: 12}}>
        <input value={q} onChange={e=>setQ(e.target.value)} style={{flex:1, padding:10}}/>
        <button onClick={ask} disabled={loading} style={{padding:10}}>{loading ? 'Asking...' : 'Ask'}</button>
      </div>
      <div style={{marginTop:16, border:'1px solid #e5e7eb', borderRadius:12, padding:16}}>
        <h3>Answer</h3>
        <p>{ans}</p>
        <div>
          {cits.map((c, i) => (
            <div key={i} style={{fontSize:12, color:'#374151', marginTop:4}}>
              • {c.url ? <a href={c.url} target="_blank">{c.source || 'source'}</a> : (c.source || 'source')}: {c.snippet || ''}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
