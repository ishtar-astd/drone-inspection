import http from './axios'

export interface HistoryRoute {
  id: number
  name: string
  description: string | null
  lineType: string
  path: string | null
  createTime: string
  line?: string
}

type NewRoute = Omit<HistoryRoute, 'id' | 'createTime'> & { line: string }

// The PostgreSQL client unwraps response.data. Fetch the file only on demand.
export const getHistoryList = () =>
  http.get<unknown, HistoryRoute[]>('/uavRouter/getHistoryPoints', { params: { summary: true } })

export const getHistoryById = (id: number) =>
  http.get<unknown, HistoryRoute>('/uavRouter/getHistoryPointsById/' + id)

export const insertHistory = (data: NewRoute) =>
  http.post<unknown, number>('/uavRouter/insertNewHistoryPoints', data)

export const deleteHistoryById = (id: number) =>
  http.delete<unknown, number>('/uavRouter/deleteHistoryPointsById/' + id)

export const updateHistory = (data: HistoryRoute) =>
  http.put<unknown, number>('/uavRouter/updateHistoryPoints', data)
