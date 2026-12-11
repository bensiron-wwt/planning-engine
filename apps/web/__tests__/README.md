# Frontend Test Infrastructure

This directory contains unit tests for the Vue.js frontend application using **Vitest** and **@vue/test-utils**.

## Setup

### Installation

Test dependencies are already configured in `package.json`. Install them with:

```bash
cd apps/web
npm install
```

### Configuration

- **Vitest Config**: `vitest.config.js` - Configures test environment (jsdom), globals, and coverage
- **Test Environment**: jsdom (simulates browser DOM)
- **Globals**: Enabled (no need to import `describe`, `it`, `expect`)

## Running Tests

```bash
# Run all tests
npm test

# Run tests in watch mode
npm test -- --watch

# Run tests with UI dashboard
npm run test:ui

# Generate coverage report
npm run test:coverage
```

## Test Structure

Tests are organized by feature in the `__tests__/` directory:

```
__tests__/
├── components/          # Vue component tests
│   └── WorkflowSteps.spec.js
├── services/            # API service tests
│   └── api.spec.js
├── stores/              # Pinia store tests
│   └── planning.spec.js
└── router/              # Vue Router tests
    └── index.spec.js
```

## Writing Tests

### Component Tests

```javascript
import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import MyComponent from '../../src/components/MyComponent.vue'

describe('MyComponent', () => {
  it('renders properly', () => {
    const wrapper = mount(MyComponent)
    expect(wrapper.exists()).toBe(true)
  })

  it('displays text', () => {
    const wrapper = mount(MyComponent, {
      props: { message: 'Hello' }
    })
    expect(wrapper.text()).toContain('Hello')
  })
})
```

### Store Tests

```javascript
import { describe, it, expect, beforeEach } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useMyStore } from '../../src/stores/myStore'

describe('MyStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('initializes with default state', () => {
    const store = useMyStore()
    expect(store.count).toBe(0)
  })

  it('increments count', () => {
    const store = useMyStore()
    store.increment()
    expect(store.count).toBe(1)
  })
})
```

### Service Tests with Mocking

```javascript
import { describe, it, expect, vi } from 'vitest'
import { apiClient } from '../../src/services/api'

vi.mock('axios')

describe('API Service', () => {
  it('calls the correct endpoint', async () => {
    const mockData = { id: 1, name: 'Test' }
    apiClient.get.mockResolvedValue({ data: mockData })
    
    const result = await apiClient.get('/endpoint')
    expect(result.data).toEqual(mockData)
  })
})
```

## Test Coverage

Generate coverage reports with:

```bash
npm run test:coverage
```

Coverage reports are generated in HTML format in the `coverage/` directory.

## Best Practices

1. **Use descriptive test names** - Clearly describe what is being tested
2. **One assertion per test** - Keep tests focused and easy to debug
3. **Use beforeEach/afterEach** - Set up and tear down test state
4. **Mock external dependencies** - Use `vi.mock()` for API calls, services, etc.
5. **Test user interactions** - Use `wrapper.trigger()` for clicks, form submissions, etc.
6. **Test edge cases** - Include tests for error states, empty data, etc.

## Resources

- [Vitest Documentation](https://vitest.dev/)
- [Vue Test Utils Documentation](https://test-utils.vuejs.org/)
- [Pinia Testing Guide](https://pinia.vuejs.org/cookbook/testing.html)

## TODO: Add Tests For

- [ ] `ExcelUploadModal.vue` - File upload and parsing
- [ ] `GeocodeEditorModal.vue` - Geocoding UI interactions
- [ ] `GeocodeErrorModal.vue` - Error display and handling
- [ ] `PlanningErrorDialog.vue` - Error dialog display
- [ ] `PlanningForm.vue` - Form validation and submission
- [ ] `RouteMap.vue` - Map rendering
- [ ] `TeamSchedule.vue` - Schedule display and interactions
- [ ] `WorkspaceSelector.vue` - Workspace selection logic
- [ ] `Login.vue` - Authentication flow
- [ ] `Planning.vue` - Planning workflow
- [ ] `Progress.vue` - Progress tracking display
- [ ] `Routes.vue` - Route display and interactions
- [ ] `Teams.vue` - Team management
- [ ] `Admin.vue` - Admin panel functionality
- [ ] `Home.vue` - Home page rendering
- [ ] Router navigation and guards
- [ ] API service error handling
- [ ] Store mutations and actions
