import { Navigate, Route, Routes } from 'react-router-dom'
import type { ReactElement } from 'react'

import { DashboardPage } from './pages/dashboard-page'
import { LoginPage } from './pages/login-page'
import { RegisterPage } from './pages/register-page'
import { getStoredToken, isTokenExpired } from './lib/auth'

function ProtectedRoute({ children }: { children: ReactElement }) {
  const token = getStoredToken()
  if (!token || isTokenExpired(token)) {
    return <Navigate to="/login" replace />
  }
  return children
}

function App() {
  return (
    <Routes>
      <Route path="/" element={<Navigate to="/login" replace />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route
        path="/dashboard"
        element={
          <ProtectedRoute>
            <DashboardPage />
          </ProtectedRoute>
        }
      />
    </Routes>
  )
}

export default App
