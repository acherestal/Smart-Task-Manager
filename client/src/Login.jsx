import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { apiFetch } from './api'

export default function Login({ setUser }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  async function submit(e) {
    e.preventDefault()
    setError('')
    try {
      const u = await apiFetch('/api/login', { method: 'POST', body: JSON.stringify({ email, password }) })
      setUser(u)
      navigate('/')
    } catch (e) {
      setError(e.message)
    }
  }

  return (
    <div style={{ padding: 24, maxWidth: 420, margin: '0 auto' }}>
      <h2>Login</h2>
      {error && <div style={{ color: 'crimson', margin: '10px 0' }}>{error}</div>}
      <form onSubmit={submit} style={{ display: 'grid', gap: 10 }}>
        <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
        <input placeholder="Password" type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
        <button>Login</button>
      </form>
      <p style={{ marginTop: 12 }}>No account? <Link to="/signup">Sign up</Link></p>
    </div>
  )
}
