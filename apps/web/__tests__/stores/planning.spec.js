import { describe, it, expect, beforeEach, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { usePlanningStore } from '../../src/stores/planning'

// Mock localStorage
const localStorageMock = (() => {
  let store = {}
  return {
    getItem: (key) => store[key] || null,
    setItem: (key, value) => { store[key] = value.toString() },
    removeItem: (key) => { delete store[key] },
    clear: () => { store = {} }
  }
})()

Object.defineProperty(window, 'localStorage', { value: localStorageMock })

describe('Planning Store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
  })

  it('initializes with default state', () => {
    const store = usePlanningStore()
    expect(store.workspace).toBe('')
    expect(store.stateAbbr).toBe('')
    expect(store.loading).toBe(false)
    expect(store.error).toBeNull()
  })

  it('sets workspace', () => {
    const store = usePlanningStore()
    store.setWorkspace('test-workspace')
    expect(store.workspace).toBe('test-workspace')
  })

  it('sets state abbreviation', () => {
    const store = usePlanningStore()
    store.setStateAbbr('CA')
    expect(store.stateAbbr).toBe('CA')
  })

  it('sets loading state', () => {
    const store = usePlanningStore()
    store.setLoading(true)
    expect(store.loading).toBe(true)
    store.setLoading(false)
    expect(store.loading).toBe(false)
  })

  it('sets error state', () => {
    const store = usePlanningStore()
    const error = 'Test error message'
    store.setError(error)
    expect(store.error).toBe(error)
  })

  it('resets store state', () => {
    const store = usePlanningStore()
    store.setWorkspace('test-workspace')
    store.setStateAbbr('CA')
    store.setError('Some error')
    
    store.reset()
    
    expect(store.workspace).toBe('')
    expect(store.stateAbbr).toBe('')
    expect(store.error).toBeNull()
  })

  it('sets user', () => {
    const store = usePlanningStore()
    store.setUser('testuser')
    expect(store.user).toBe('testuser')
  })

  it('updates plan request', () => {
    const store = usePlanningStore()
    store.updatePlanRequest({ use_clusters: true, fast_mode: true })
    expect(store.planRequest.use_clusters).toBe(true)
    expect(store.planRequest.fast_mode).toBe(true)
  })

  it('sets plan result', () => {
    const store = usePlanningStore()
    const result = { routes: [], summary: {} }
    store.setPlanResult(result)
    expect(store.planResult).toEqual(result)
  })
})
