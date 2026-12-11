import { describe, it, expect, beforeEach, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import WorkflowSteps from '../../src/components/WorkflowSteps.vue'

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

describe('WorkflowSteps Component', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    localStorage.clear()
  })

  it('renders properly', () => {
    const wrapper = mount(WorkflowSteps, {
      global: {
        plugins: [createPinia()],
        stubs: {
          'v-stepper': true,
          'v-stepper-item': true
        }
      }
    })
    expect(wrapper.exists()).toBe(true)
  })

  it('is a Vue component', () => {
    const wrapper = mount(WorkflowSteps, {
      global: {
        plugins: [createPinia()],
        stubs: {
          'v-stepper': true,
          'v-stepper-item': true
        }
      }
    })
    expect(wrapper.vm).toBeDefined()
  })
})
