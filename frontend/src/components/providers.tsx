'use client'

import { useEffect } from 'react'
import { useAuthStore } from '@/store/auth'
import { useAppStore } from '@/store/app'

export function Providers({ children }: { children: React.ReactNode }) {
  const { checkAuth, isLoading } = useAuthStore()
  const { setTheme } = useAppStore()

  useEffect(() => {
    // Check authentication status on app load
    checkAuth()
  }, [checkAuth])

  useEffect(() => {
    // Apply theme on mount
    const savedTheme = localStorage.getItem('app-storage')
    if (savedTheme) {
      try {
        const parsed = JSON.parse(savedTheme)
        if (parsed.state?.theme) {
          setTheme(parsed.state.theme)
        }
      } catch (error) {
        console.error('Error parsing theme from localStorage:', error)
      }
    }
  }, [setTheme])

  return <>{children}</>
}
