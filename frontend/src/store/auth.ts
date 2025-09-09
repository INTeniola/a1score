import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { User } from '@/types'
import apiClient from '@/lib/api'
import toast from 'react-hot-toast'

interface AuthState {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  login: (email: string, password: string) => Promise<boolean>
  register: (email: string, username: string, password: string) => Promise<boolean>
  logout: () => void
  checkAuth: () => Promise<void>
  updateUser: (user: Partial<User>) => void
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,

      login: async (email: string, password: string) => {
        set({ isLoading: true })
        try {
          const response = await apiClient.login(email, password)
          const user = await apiClient.getCurrentUser()
          
          set({
            user,
            isAuthenticated: true,
            isLoading: false,
          })
          
          toast.success('Welcome back!')
          return true
        } catch (error: any) {
          set({ isLoading: false })
          const message = error.response?.data?.detail || 'Login failed'
          toast.error(message)
          return false
        }
      },

      register: async (email: string, username: string, password: string) => {
        set({ isLoading: true })
        try {
          await apiClient.register(email, username, password)
          
          // Auto-login after registration
          const success = await get().login(email, password)
          if (success) {
            toast.success('Account created successfully!')
          }
          return success
        } catch (error: any) {
          set({ isLoading: false })
          const message = error.response?.data?.detail || 'Registration failed'
          toast.error(message)
          return false
        }
      },

      logout: () => {
        apiClient.logout()
        set({
          user: null,
          isAuthenticated: false,
        })
        toast.success('Logged out successfully')
      },

      checkAuth: async () => {
        set({ isLoading: true })
        try {
          const user = await apiClient.getCurrentUser()
          set({
            user,
            isAuthenticated: true,
            isLoading: false,
          })
        } catch (error) {
          set({
            user: null,
            isAuthenticated: false,
            isLoading: false,
          })
        }
      },

      updateUser: (userData: Partial<User>) => {
        const currentUser = get().user
        if (currentUser) {
          set({
            user: { ...currentUser, ...userData },
          })
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)
