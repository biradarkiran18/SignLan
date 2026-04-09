import { create } from 'zustand'

export const useAuthStore = create((set) => ({
  user: null,
  token: null,
  isAuthenticated: false,
  
  setUser: (user) => set({ user, isAuthenticated: !!user }),
  setToken: (token) => set({ token }),
  logout: () => set({ user: null, token: null, isAuthenticated: false }),
}))

export const useGestureStore = create((set) => ({
  predictions: [],
  isConnecting: false,
  error: null,
  
  addPrediction: (prediction) =>
    set((state) => ({
      predictions: [...state.predictions, prediction].slice(-10),
    })),
  clearPredictions: () => set({ predictions: [] }),
  setConnecting: (connecting) => set({ isConnecting: connecting }),
  setError: (error) => set({ error }),
}))
