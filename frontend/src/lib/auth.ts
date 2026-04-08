import { jwtDecode } from 'jwt-decode'

const TOKEN_KEY = 'auth_token'

type JwtPayload = {
  exp?: number
  email?: string
}

export function getStoredToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setStoredToken(token: string) {
  localStorage.setItem(TOKEN_KEY, token)
}

export function clearStoredToken() {
  localStorage.removeItem(TOKEN_KEY)
}

export function isTokenExpired(token: string): boolean {
  try {
    const payload = jwtDecode<JwtPayload>(token)
    if (!payload.exp) return true
    return payload.exp * 1000 <= Date.now()
  } catch {
    return true
  }
}

export function getTokenEmail(token: string): string | null {
  try {
    return jwtDecode<JwtPayload>(token).email ?? null
  } catch {
    return null
  }
}
