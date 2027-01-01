export { ipConfig } from './server-ip'

export const SN = {
    M3T_device: (import.meta.env.VITE_SN_M3T_DEVICE || ''),
    M3T_gateway: (import.meta.env.VITE_SN_M3T_GATEWAY || ''),
    M350RTK_device: (import.meta.env.VITE_SN_M350RTK_DEVICE || ''),
    M350RTK_gateway: (import.meta.env.VITE_SN_M350RTK_GATEWAY || ''),
    DOCK2_device: (import.meta.env.VITE_SN_DOCK2_DEVICE || ''),
    DOCK2_gateway: (import.meta.env.VITE_SN_DOCK2_GATEWAY || ''),
}
