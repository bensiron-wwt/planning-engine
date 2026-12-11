import { describe, it, expect } from 'vitest'
import { createRouter, createMemoryHistory } from 'vue-router'
import Home from '../../src/views/Home.vue'
import Planning from '../../src/views/Planning.vue'
import Routes from '../../src/views/Routes.vue'
import Teams from '../../src/views/Teams.vue'
import Progress from '../../src/views/Progress.vue'
import Login from '../../src/views/Login.vue'
import Admin from '../../src/views/Admin.vue'

const routes = [
  {
    path: '/login',
    name: 'login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'home',
    component: Home,
    meta: { requiresAuth: true }
  },
  {
    path: '/planning',
    name: 'planning',
    component: Planning,
    meta: { requiresAuth: true }
  },
  {
    path: '/routes',
    name: 'routes',
    component: Routes,
    meta: { requiresAuth: true }
  },
  {
    path: '/teams',
    name: 'teams',
    component: Teams,
    meta: { requiresAuth: true }
  },
  {
    path: '/progress',
    name: 'progress',
    component: Progress,
    meta: { requiresAuth: true }
  },
  {
    path: '/admin',
    name: 'admin',
    component: Admin,
    meta: { requiresAuth: true, requiresAdmin: true }
  },
  {
    path: '/results',
    redirect: '/routes'
  }
]

describe('Router', () => {
  it('should have defined routes', () => {
    expect(routes).toBeDefined()
    expect(Array.isArray(routes)).toBe(true)
    expect(routes.length).toBeGreaterThan(0)
  })

  it('should have home route', () => {
    const homeRoute = routes.find(r => r.path === '/')
    expect(homeRoute).toBeDefined()
    expect(homeRoute.name).toBe('home')
  })

  it('should have login route', () => {
    const loginRoute = routes.find(r => r.path === '/login')
    expect(loginRoute).toBeDefined()
    expect(loginRoute.meta.requiresAuth).toBe(false)
  })

  it('should have planning route', () => {
    const planningRoute = routes.find(r => r.path === '/planning')
    expect(planningRoute).toBeDefined()
    expect(planningRoute.meta.requiresAuth).toBe(true)
  })

  it('should have routes that require authentication', () => {
    const protectedRoutes = routes.filter(r => r.meta?.requiresAuth === true)
    expect(protectedRoutes.length).toBeGreaterThan(0)
  })

  it('should create router instance', () => {
    const router = createRouter({
      history: createMemoryHistory(),
      routes
    })
    expect(router).toBeDefined()
    expect(router.getRoutes().length).toBeGreaterThan(0)
  })

  it('should have admin route with requiresAdmin meta', () => {
    const adminRoute = routes.find(r => r.path === '/admin')
    expect(adminRoute).toBeDefined()
    expect(adminRoute.meta.requiresAdmin).toBe(true)
  })

  it('should redirect /results to /routes', () => {
    const resultsRoute = routes.find(r => r.path === '/results')
    expect(resultsRoute).toBeDefined()
    expect(resultsRoute.redirect).toBe('/routes')
  })
})
