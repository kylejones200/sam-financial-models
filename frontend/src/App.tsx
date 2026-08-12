import { useState, useEffect } from 'react'
import { ModelSelector } from './components/ModelSelector'
import { SingleOwnerForm } from './components/SingleOwnerForm'
import { CommunitySolarForm } from './components/CommunitySolarForm'
import { MerchantForm } from './components/MerchantForm'
import { LeveragedFlipForm } from './components/LeveragedFlipForm'
import { AllEquityFlipForm } from './components/AllEquityFlipForm'
import { SaleLeasebackForm } from './components/SaleLeasebackForm'
import { ResidentialForm } from './components/ResidentialForm'
import { CommercialForm } from './components/CommercialForm'
import { ThirdPartyForm } from './components/ThirdPartyForm'
import {
  ResultsSingleOwner,
  ResultsCommunitySolar,
  ResultsMerchant,
  ResultsLeveragedFlip,
  ResultsAllEquityFlip,
  ResultsSaleLeaseback,
  ResultsResidential,
  ResultsCommercial,
  ResultsThirdParty,
} from './components/Results'
import {
  computeSingleOwner,
  computeCommunitySolar,
  computeMerchant,
  computeLeveragedFlip,
  computeAllEquityFlip,
  computeSaleLeaseback,
  computeResidential,
  computeCommercial,
  computeThirdParty,
  healthCheck,
} from './api'
import type { ModelId } from './types'
import type {
  SingleOwnerResponse,
  CommunitySolarResponse,
  MerchantResponse,
  LeveragedFlipResponse,
  AllEquityFlipResponse,
  SaleLeasebackResponse,
  ResidentialResponse,
  CommercialResponse,
  ThirdPartyResponse,
} from './types'
type Result =
  | { model: 'single-owner'; data: SingleOwnerResponse }
  | { model: 'community-solar'; data: CommunitySolarResponse }
  | { model: 'merchant'; data: MerchantResponse }
  | { model: 'leveraged-flip'; data: LeveragedFlipResponse }
  | { model: 'all-equity-flip'; data: AllEquityFlipResponse }
  | { model: 'sale-leaseback'; data: SaleLeasebackResponse }
  | { model: 'residential'; data: ResidentialResponse }
  | { model: 'commercial'; data: CommercialResponse }
  | { model: 'third-party'; data: ThirdPartyResponse }

export default function App() {
  const [model, setModel] = useState<ModelId>('single-owner')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<Result | null>(null)
  const [apiOk, setApiOk] = useState<boolean | null>(null)

  useEffect(() => {
    healthCheck()
      .then(() => setApiOk(true))
      .catch(() => setApiOk(false))
  }, [])

  const run = async <T,>(fn: (body: T) => Promise<unknown>, body: T, modelKey: Result['model']) => {
    setError(null)
    setResult(null)
    setLoading(true)
    try {
      const data = await fn(body)
      setResult({ model: modelKey, data } as Result)
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Request failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-[960px] mx-auto px-6 py-10">
      <header className="mb-10 pb-8 border-b border-border">
        <h1 className="m-0 mb-2 text-2xl font-bold tracking-tight text-text">SAM Financial Models</h1>
        <p className="m-0 text-muted text-[0.9375rem]">NREL-style PPA and project finance calculations</p>
        {apiOk === false && (
          <p className="text-error mt-3 text-sm flex items-center gap-2">
            <span className="inline-block w-2 h-2 rounded-full bg-error animate-pulse" aria-hidden />
            API not reachable. Start the backend on port 9000 (e.g. <code className="bg-surface-elevated px-1.5 py-0.5 rounded text-xs font-mono">./run.sh</code>).
          </p>
        )}
      </header>

      <ModelSelector value={model} onChange={setModel} />

      {model === 'single-owner' && (
        <>
          <SingleOwnerForm
            onSubmit={(body) => run(computeSingleOwner, body, 'single-owner')}
            loading={loading}
          />
          {result?.model === 'single-owner' && <ResultsSingleOwner data={result.data} />}
        </>
      )}

      {model === 'community-solar' && (
        <>
          <CommunitySolarForm
            onSubmit={(body) => run(computeCommunitySolar, body, 'community-solar')}
            loading={loading}
          />
          {result?.model === 'community-solar' && <ResultsCommunitySolar data={result.data} />}
        </>
      )}

      {model === 'merchant' && (
        <>
          <MerchantForm
            onSubmit={(body) => run(computeMerchant, body, 'merchant')}
            loading={loading}
          />
          {result?.model === 'merchant' && <ResultsMerchant data={result.data} />}
        </>
      )}

      {model === 'leveraged-flip' && (
        <>
          <LeveragedFlipForm
            onSubmit={(body) => run(computeLeveragedFlip, body, 'leveraged-flip')}
            loading={loading}
          />
          {result?.model === 'leveraged-flip' && <ResultsLeveragedFlip data={result.data} />}
        </>
      )}

      {model === 'all-equity-flip' && (
        <>
          <AllEquityFlipForm
            onSubmit={(body) => run(computeAllEquityFlip, body, 'all-equity-flip')}
            loading={loading}
          />
          {result?.model === 'all-equity-flip' && <ResultsAllEquityFlip data={result.data} />}
        </>
      )}

      {model === 'sale-leaseback' && (
        <>
          <SaleLeasebackForm
            onSubmit={(body) => run(computeSaleLeaseback, body, 'sale-leaseback')}
            loading={loading}
          />
          {result?.model === 'sale-leaseback' && <ResultsSaleLeaseback data={result.data} />}
        </>
      )}

      {model === 'residential' && (
        <>
          <ResidentialForm
            onSubmit={(body) => run(computeResidential, body, 'residential')}
            loading={loading}
          />
          {result?.model === 'residential' && <ResultsResidential data={result.data} />}
        </>
      )}

      {model === 'commercial' && (
        <>
          <CommercialForm
            onSubmit={(body) => run(computeCommercial, body, 'commercial')}
            loading={loading}
          />
          {result?.model === 'commercial' && <ResultsCommercial data={result.data} />}
        </>
      )}

      {model === 'third-party' && (
        <>
          <ThirdPartyForm
            onSubmit={(body) => run(computeThirdParty, body, 'third-party')}
            loading={loading}
          />
          {result?.model === 'third-party' && <ResultsThirdParty data={result.data} />}
        </>
      )}

      {error && (
        <div className="bg-error/10 border border-error/50 text-error py-3 px-4 rounded-lg mt-4 text-sm">
          {error}
        </div>
      )}
    </div>
  )
}
