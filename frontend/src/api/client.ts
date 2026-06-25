import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

client.interceptors.request.use((config) => {
  const userId = localStorage.getItem('user_id')
  if (userId) {
    if (config.method === 'post' || config.method === 'patch' || config.method === 'put') {
      if (config.data instanceof FormData) {
        config.data.append('user_id', userId)
      } else if (typeof config.data === 'object') {
        config.data = { ...config.data, user_id: userId }
      }
    }
    if ((config.method === 'get' || config.method === 'delete') && !config.params?.user_id) {
      config.params = { ...config.params, user_id: userId }
    }
  }
  return config
})

export function getUserId(): string {
  return localStorage.getItem('user_id') || ''
}

export default client
