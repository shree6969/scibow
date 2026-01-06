export const getApiBaseUrl = (): string => {
  if (import.meta.env.VITE_API_BASE_URL) {
    return import.meta.env.VITE_API_BASE_URL
  }
  const protocol = window.location.protocol
  const host = window.location.host
  return `${protocol}//${host}`
}

