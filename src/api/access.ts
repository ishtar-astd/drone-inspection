import { ELocalStorageKey } from '@/types'

export interface User {
  user_id: string
  username: string
  user_type: 1 | 2
  role_id: number
  role_name: string
  mqtt_username: string
  email: string
  is_vip: number
  create_time: number
  last_login?: number
}

export interface Role {
  id: number
  name: string
  kind?: 'admin' | 'member'
  description: string
  view_users: number
  review_users: number
  members: number
  created_at: number
}

export interface Review {
  id: number
  username: string
  email: string
  status: 'pending' | 'approved' | 'rejected'
  created_at: number
  reviewed_at?: number
  reviewed_by?: string
  note: string
}

export interface AccessList {
  admin: boolean
  view_users: boolean
  review_users: boolean
  current_id: string
  workspace_name: string
  roles?: Role[]
  rows?: User[] | Review[]
}

export const userPattern = '[A-Za-z0-9_.\\-]{5,32}'
export const userHint = '5–32 位字母、数字、点、下划线或短横线'

export async function access<T = void>(path: string, method = 'GET', payload?: object): Promise<T> {
  const headers: Record<string, string> = { 'Content-Type': 'application/json' }
  if (path !== 'apply') headers['x-auth-token'] = localStorage.getItem(ELocalStorageKey.Token) || ''
  const controller = new AbortController()
  const timer = window.setTimeout(() => controller.abort(), 15000)
  try {
    const response = await fetch('/api/manage/api/v1/access/' + path, {
      method, headers, signal: controller.signal, cache: 'no-store',
      body: payload && JSON.stringify(payload),
    })
    if (response.status === 401) throw new Error('登录已失效，请重新登录')
    const result = await response.json().catch(() => null)
    if (!response.ok || result?.code !== 0) {
      throw new Error(result?.message || '无法连接账号服务，请检查后端并重试')
    }
    return result.data
  } catch (error) {
    if (error instanceof TypeError || controller.signal.aborted) throw new Error('账号服务未响应，请刷新确认后再试')
    throw error
  } finally {
    window.clearTimeout(timer)
  }
}
