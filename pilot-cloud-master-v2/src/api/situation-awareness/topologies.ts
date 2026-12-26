import request from '@/api/http/request'
import { ELocalStorageKey } from '@/types/enums'

// Device topology belongs to the same Cloud API and workspace as the active login.
export async function getTopologies() {
  const workspaceId = localStorage.getItem(ELocalStorageKey.WorkspaceId)
  if (!workspaceId) return
  const response = await request.get(`/manage/api/v1/workspaces/${encodeURIComponent(workspaceId)}/devices/topologies`)
  return response.data
}
