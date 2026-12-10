
import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: () => import('../views/HomeView.vue')
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/LoginView.vue')
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('../views/RegisterView.vue')
  },
  {
    path: '/dashboard',
    name: 'Dashboard',
    component: () => import('../views/DashboardView.vue')
  },
  {
    path: '/jobs',
    name: 'Jobs',
    component: () => import('../views/JobsView.vue')
  },
  {
    path: '/jobs/:id',
    name: 'JobDetails',
    component: () => import('../views/JobDetailsView.vue')
  },
  {
    path: '/profile',
    name: 'Profile',
    component: () => import('../views/ProfileView.vue')
  },
  {
    path: '/my-proposals',
    name: 'MyProposals',
    component: () => import('../views/MyProposalsView.vue')
  },
  {
    path: '/received-proposals',
    name: 'ReceivedProposals',
    component: () => import('../views/ReceivedProposalsView.vue')
  },
  {
    path: '/contracts',
    name: 'Contracts',
    component: () => import('../views/ContractsView.vue')
  },
  {
  path: '/payments',
  name: 'Payments',
  component: () => import('../views/PaymentsView.vue')
  },
  {
  path: '/reviews',
  name: 'Reviews',
  component: () => import('../views/ReviewsView.vue')
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
