const API_BASE = import.meta.env.VITE_API_URL ?? 'http://127.0.0.1:9000'

async function post<T>(path: string, body: object): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(Array.isArray(err.detail) ? err.detail.map((e: { msg: string }) => e.msg).join(', ') : err.detail || res.statusText)
  }
  return res.json()
}

export async function computeSingleOwner(body: import('./types').SingleOwnerRequest) {
  return post<import('./types').SingleOwnerResponse>('/ppa/single-owner/compute', body)
}

export async function computeCommunitySolar(body: import('./types').CommunitySolarRequest) {
  return post<import('./types').CommunitySolarResponse>('/ppa/community-solar/compute', body)
}

export async function computeMerchant(body: import('./types').MerchantRequest) {
  return post<import('./types').MerchantResponse>('/ppa/merchant/compute', body)
}

export async function computeLeveragedFlip(body: import('./types').LeveragedFlipRequest) {
  return post<import('./types').LeveragedFlipResponse>('/ppa/leveraged-flip/compute', body)
}

export async function computeAllEquityFlip(body: import('./types').AllEquityFlipRequest) {
  return post<import('./types').AllEquityFlipResponse>('/ppa/all-equity-flip/compute', body)
}

export async function computeSaleLeaseback(body: import('./types').SaleLeasebackRequest) {
  return post<import('./types').SaleLeasebackResponse>('/ppa/sale-leaseback/compute', body)
}

export async function computeResidential(body: import('./types').ResidentialRequest) {
  return post<import('./types').ResidentialResponse>('/btm/residential/compute', body)
}

export async function computeCommercial(body: import('./types').CommercialRequest) {
  return post<import('./types').CommercialResponse>('/btm/commercial/compute', body)
}

export async function computeThirdParty(body: import('./types').ThirdPartyRequest) {
  return post<import('./types').ThirdPartyResponse>('/btm/third-party/compute', body)
}

export async function healthCheck(): Promise<{ status: string }> {
  const res = await fetch(`${API_BASE}/health`)
  if (!res.ok) throw new Error('API unavailable')
  return res.json()
}
