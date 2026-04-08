import { useCallback, useMemo, useState } from 'react'
import { Navigate, useNavigate } from 'react-router-dom'

import { FetchVectorLocations } from '../components/fetch-vector-locations'
import { Button } from '../components/ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '../components/ui/card'
import { clearStoredToken, getStoredToken, getTokenEmail, isTokenExpired } from '../lib/auth'

export function DashboardPage() {
  const apiBase = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'
  const navigate = useNavigate()
  const [status, setStatus] = useState('')

  const token = getStoredToken()
  const expired = !token || isTokenExpired(token)
  const email = useMemo(() => (token ? getTokenEmail(token) : null), [token])

  if (expired) {
    clearStoredToken()
    return <Navigate to="/login" replace />
  }

  const touchLastLogin = async () => {
    setStatus('Calling protected endpoint...')
    try {
      const response = await fetch(`${apiBase}/api/users/last-login`, {
        method: 'PATCH',
        headers: { Authorization: `Bearer ${token}` },
      })
      const payload = await response.json()
      if (!response.ok) throw new Error(payload.detail ?? 'Request failed')
      setStatus(`Last login updated for ${payload.email}`)
    } catch (error) {
      clearStoredToken()
      setStatus(error instanceof Error ? error.message : 'Unexpected error')
      navigate('/login')
    }
  }

  const logout = () => {
    clearStoredToken()
    navigate('/login')
  }

  const redirectToLogin = useCallback(() => {
    navigate('/login')
  }, [navigate])

  return (
    <main className="min-h-screen bg-slate-950 px-4 py-10">
      <div className="mx-auto flex w-full max-w-2xl flex-col gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Dashboard</CardTitle>
            <CardDescription>
              Signed in as <span className="text-slate-200">{email ?? 'unknown'}</span>.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <Button onClick={touchLastLogin}>Call protected endpoint</Button>
            <Button variant="outline" onClick={logout}>
              Logout
            </Button>
            {status && <p className="text-sm text-slate-300">{status}</p>}
          </CardContent>
        </Card>

        <FetchVectorLocations apiBase={apiBase} onUnauthorized={redirectToLogin} />
      </div>
    </main>
  )
}
