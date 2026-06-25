import client from './client'

export async function getProfile(): Promise<any> {
  const res = await client.get('/profile')
  return res.data
}

export async function updateProfile(data: Record<string, any>): Promise<any> {
  const res = await client.patch('/profile', data)
  return res.data
}

export async function clearMemory(): Promise<any> {
  const res = await client.delete('/profile/memory')
  return res.data
}

export async function generatePlan(data: Record<string, any>): Promise<any> {
  const res = await client.post('/plans/generate', data)
  return res.data
}

export async function getCurrentPlan(): Promise<any> {
  const res = await client.get('/plans/current')
  return res.data
}

export async function getPlans(): Promise<any> {
  const res = await client.get('/plans')
  return res.data
}

export async function getPlan(id: string): Promise<any> {
  const res = await client.get(`/plans/${id}`)
  return res.data
}

export async function updatePlan(data: Record<string, any>): Promise<any> {
  const res = await client.patch('/plans/current', data)
  return res.data
}

export async function schoolSelect(data: { candidates?: any[] } = {}): Promise<any> {
  const res = await client.post('/school-select', data)
  return res.data
}
