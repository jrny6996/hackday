import { useCallback, useEffect, useState } from 'react'

import { Button } from './ui/button'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card'
import { LOCATION_EMBEDDING_DIM, type LocationRecord } from '../lib/locations'
import { clearStoredToken, getStoredToken } from '../lib/auth'

type Props = {
  apiBase: string
  onUnauthorized?: () => void
}

/**
 * Loads pgvector-backed locations from the protected API using the JWT in storage.
 */
export function FetchVectorLocations({ apiBase, onUnauthorized }: Props) {
  const [rows, setRows] = useState<LocationRecord[] | null>(null)
  const [nearest, setNearest] = useState<LocationRecord[] | null>(null)
  const [loading, setLoading] = useState(true)
  const [nearestLoading, setNearestLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleUnauthorized = useCallback(() => {
    clearStoredToken()
    onUnauthorized?.()
  }, [onUnauthorized])

  const loadList = useCallback(async () => {
    setError(null)
    setLoading(true)
    try {
      const token = getStoredToken()
      if (!token) {
        handleUnauthorized()
        return
      }
      const headers: HeadersInit = {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      }
      const response = await fetch(`${apiBase}/api/locations`, { headers })
      if (response.status === 401) {
        handleUnauthorized()
        return
      }
      const payload = await response.json()
      if (!response.ok) throw new Error(typeof payload.detail === 'string' ? payload.detail : 'Failed to load locations')
      setRows(payload as LocationRecord[])
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Request failed')
    } finally {
      setLoading(false)
    }
  }, [apiBase, handleUnauthorized])

  useEffect(() => {
    void loadList()
  }, [loadList])

  const runNearest = async () => {
    setError(null)
    setNearestLoading(true)
    try {
      const token = getStoredToken()
      if (!token) {
        handleUnauthorized()
        return
      }
      // Example query vector (same dimension as DB); tune to see ordering change.
      const query = [0.88, 0.07, 0.03, 0.02].slice(0, LOCATION_EMBEDDING_DIM)
      const headers: HeadersInit = {
        Authorization: `Bearer ${token}`,
        'Content-Type': 'application/json',
      }
      const response = await fetch(`${apiBase}/api/locations/nearest`, {
        method: 'POST',
        headers,
        body: JSON.stringify({ query, limit: 5 }),
      })
      if (response.status === 401) {
        handleUnauthorized()
        return
      }
      const payload = await response.json()
      if (!response.ok) throw new Error(typeof payload.detail === 'string' ? payload.detail : 'Nearest search failed')
      setNearest(payload as LocationRecord[])
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Request failed')
    } finally {
      setNearestLoading(false)
    }
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Vector locations (pgvector)</CardTitle>
        <CardDescription>
          Data from <code className="text-slate-300">GET /api/locations</code> (Bearer required). Nearest uses{' '}
          <code className="text-slate-300">POST /api/locations/nearest</code>.
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="flex flex-wrap gap-2">
          <Button type="button" variant="secondary" size="sm" onClick={() => void loadList()} disabled={loading}>
            {loading ? 'Loading…' : 'Refresh list'}
          </Button>
          <Button type="button" variant="outline" size="sm" onClick={() => void runNearest()} disabled={nearestLoading}>
            {nearestLoading ? 'Searching…' : 'Run nearest (sample query)'}
          </Button>
        </div>

        {error && <p className="text-sm text-red-400">{error}</p>}

        <div>
          <h4 className="mb-2 text-sm font-medium text-slate-300">All locations</h4>
          {loading && rows === null ? (
            <p className="text-sm text-slate-500">Loading…</p>
          ) : rows && rows.length === 0 ? (
            <p className="text-sm text-slate-500">No rows returned.</p>
          ) : (
            <ul className="space-y-2 text-sm">
              {rows?.map((r) => (
                <li key={r.id} className="rounded-md border border-slate-800 bg-slate-900/50 px-3 py-2">
                  <div className="font-medium text-slate-200">{r.name}</div>
                  <div className="mt-1 font-mono text-xs text-slate-500">
                    [{r.embedding.map((n) => n.toFixed(3)).join(', ')}]
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        {nearest && nearest.length > 0 && (
          <div>
            <h4 className="mb-2 text-sm font-medium text-slate-300">Nearest (sample query)</h4>
            <ol className="list-decimal space-y-1 pl-5 text-sm text-slate-300">
              {nearest.map((r) => (
                <li key={r.id}>{r.name}</li>
              ))}
            </ol>
          </div>
        )}
      </CardContent>
    </Card>
  )
}
