import { createRouter, createWebHistory } from 'vue-router'
import AuthView from '../views/AuthView.vue'
import AdminDashboardView from '../views/AdminDashboardView.vue'
import StaffDashboardView from '../views/StaffDashboardView.vue'
import UserDashboardView from '../views/UserDashboardView.vue'
import HomeView from '../views/HomeView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: 'home', component: HomeView },
    {
      path: '/login',
      name: 'login',
      component: AuthView,
      props: { role: 'user', mode: 'login' },
    },
    {
      path: '/signup',
      name: 'signup',
      component: AuthView,
      props: { role: 'user', mode: 'signup' },
    },
    {
      path: '/user',
      name: 'user-dashboard',
      component: UserDashboardView,
      meta: { requiresUser: true },
    },
    {
      path: '/admin/login',
      name: 'admin-login',
      component: AuthView,
      props: { role: 'admin', mode: 'login' },
    },
    {
      path: '/admin',
      name: 'admin-dashboard',
      component: AdminDashboardView,
      meta: { requiresAdmin: true },
    },
    {
      path: '/staff/login',
      name: 'staff-login',
      component: AuthView,
      props: { role: 'staff', mode: 'login' },
    },
    {
      path: '/staff',
      name: 'staff-dashboard',
      component: StaffDashboardView,
      meta: { requiresStaff: true },
    },
  ],
})

router.beforeEach((to) => {
  if (to.meta.requiresAdmin && sessionStorage.getItem('user_role') !== 'admin') {
    return { name: 'admin-login' }
  }
  if (to.meta.requiresAdmin && !sessionStorage.getItem('access_token')) {
    return { name: 'admin-login' }
  }
  if (to.meta.requiresStaff && sessionStorage.getItem('user_role') !== 'staff') {
    return { name: 'staff-login' }
  }
  if (to.meta.requiresStaff && !sessionStorage.getItem('access_token')) {
    return { name: 'staff-login' }
  }
  if (to.meta.requiresUser && sessionStorage.getItem('user_role') !== 'user') {
    return { name: 'login' }
  }
  if (to.meta.requiresUser && !sessionStorage.getItem('access_token')) {
    return { name: 'login' }
  }
})

export default router
