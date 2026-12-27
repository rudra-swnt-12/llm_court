import { lazy, StrictMode, Suspense, useEffect, useRef, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Landing } from './landing'
import { LoadBoundary } from './load-boundary'
import '@fontsource/instrument-serif/latin-400.css'
import '@fontsource/instrument-serif/latin-400-italic.css'
import '@fontsource/space-grotesk/latin-600.css'
import '@fontsource/geist/latin-400.css'
import '@fontsource/geist/latin-600.css'
import '@fontsource/ibm-plex-mono/latin-400.css'
import './style.css'
import './court.css'

const DesignReference = lazy(() => import('./design').then(module => ({ default: module.DesignReference })))
const OwnerInvestigation = lazy(() => import('./owner').then(module => ({ default: module.OwnerInvestigation })))
const AccountPanel = lazy(() => import('./account').then(module => ({ default: module.AccountPanel })))
const PublicCases = lazy(() => import('./public-cases').then(module => ({ default: module.PublicCases })))
const GuidedReplay = lazy(() => import('./guided-replay'))
const ReferenceTrial = lazy(() => import('./reference-trial'))

const ownerEnabled = import.meta.env.VITE_ENABLE_OWNER_UI === 'true'

type Theme = 'dark' | 'light'
type Screen = 'home' | 'trial' | 'owner' | 'design' | 'account' | 'public' | 'reference'

function fromHash(): { screen: Screen; id?: string } {
  const [route, id] = location.hash.slice(1).split('/')
  if (route === 'reference') return { screen: route }
  if (import.meta.env.DEV && route === 'design') return { screen: 'design' }
  if (ownerEnabled && (route === 'owner' || route === 'public' || route === 'account')) {
    return { screen: route, id: id && /^[0-9a-f-]{36}$/i.test(id) ? id : undefined }
  }
  return { screen: route === 'trial' ? 'trial' : 'home' }
}

function loadPreference(key: string) {
  try { return localStorage.getItem(key) } catch { return null }
}

function savePreference(key: string, value: string) {
  try { localStorage.setItem(key, value) } catch { /* Storage is optional in replay. */ }
}

function focusMain(scroll = false) {
  const main = document.getElementById('main')
  if (!main) return
  main.tabIndex = -1
  main.focus({ preventScroll: !scroll })
}

function RouteFocus({ route, pending }: { route: string; pending: { current: boolean } }) {
  useEffect(() => {
    if (pending.current) {
      pending.current = false
      focusMain()
    }
  }, [route, pending])
  return null
}

function App() {
  const [theme, setTheme] = useState<Theme>(() => loadPreference('llm-court-theme') === 'light' ? 'light' : 'dark')
  const [{ screen, id }, setRoute] = useState(fromHash)
  const routeFocus = useRef(false)
  useEffect(() => {
    const onHash = () => {
      if (location.hash === '#main') return
      routeFocus.current = true
      setRoute(fromHash())
    }
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])
  const storedStep = Number(loadPreference('llm-court-step'))
  const savedStep = Number.isInteger(storedStep) && storedStep >= 1 && storedStep <= 8 ? storedStep : 1
  const [landingTheme, setLandingTheme] = useState<Theme>(() => (loadPreference('llm-court-landing-theme') ?? loadPreference('llm-court-theme')) === 'dark' ? 'dark' : 'light')
  const displayTheme = screen === 'home' ? landingTheme : theme
  document.documentElement.dataset.theme = displayTheme
  document.documentElement.dataset.screen = screen

  function navigate(next: Screen, caseId?: string) {
    if (next === screen && caseId === id) return
    routeFocus.current = true
    history.pushState(null, '', next === 'home' ? location.pathname : `#${next}${caseId ? '/' + caseId : ''}`)
    setRoute({ screen: next, id: caseId })
    window.scrollTo(0, 0)
  }

  function toggleTheme() {
    const next = displayTheme === 'dark' ? 'light' : 'dark'
    if (screen === 'home') {
      setLandingTheme(next)
      savePreference('llm-court-landing-theme', next)
      return
    }
    setTheme(next)
    savePreference('llm-court-theme', next)
  }

  return (
    <>
      <a className="skip" href="#main" onClick={event => {
        event.preventDefault()
        routeFocus.current = !document.querySelector('#main:not(.route-loading)')
        focusMain(true)
      }}>Skip to content</a>
      <header className="topbar">
        <button className="brand plain" onClick={() => navigate('home')}>
          <span className="brand-mark" aria-hidden="true">◫</span> LLM COURT
        </button>
        <nav aria-label="Main navigation">
          <button className="plain theme" onClick={toggleTheme}>{displayTheme === 'dark' ? 'Light theme' : 'Dark theme'}</button>
          {ownerEnabled && screen !== 'trial' && screen !== 'design' && <>
            <button className="plain" onClick={() => navigate('public')}>Public Cases</button>
            <button className="plain" onClick={() => navigate('account')}>My Cases / Account</button>
          </>}
          {ownerEnabled && screen === 'home' && <button className="nav-trial" onClick={() => navigate('owner')}>Investigate</button>}
          {screen === 'owner' && <button className="nav-trial" onClick={() => navigate('home')}>Exit workspace</button>}
          {screen === 'home' && <button className="nav-trial" onClick={() => navigate('trial')}>Open trial <span aria-hidden="true">↗</span></button>}
          {screen === 'reference' && <button className="nav-trial" onClick={() => navigate('home')}>Exit reference</button>}
          {screen === 'trial' && <button className="nav-trial" onClick={() => navigate('home')}>Exit replay</button>}
        </nav>
      </header>
      <LoadBoundary key={`${screen}:${id ?? ''}`} fallback={<main id="main" className="route-loading"><p role="alert">This Court view could not be loaded.</p><button onClick={() => location.reload()}>Reload view</button></main>}>
      <Suspense fallback={<main id="main" className="route-loading" role="status">Loading Court records…</main>}>
      {screen === 'design' ? <DesignReference /> : screen === 'owner' ? <OwnerInvestigation key={id ?? 'new'} initialCase={id} theme={displayTheme} />
        : screen === 'account' ? <AccountPanel openCase={caseId => navigate('owner', caseId)} newCase={() => navigate('owner')} />
          : screen === 'public' ? <PublicCases theme={displayTheme} caseId={id ?? null} openCase={caseId => navigate('public', caseId)}
            closeCase={() => navigate('public')} account={() => navigate('account')} />
            : screen === 'reference' ? <ReferenceTrial theme={displayTheme} />
              : screen === 'home' ? <Landing resume={savedStep > 1} replay={() => navigate('trial')} reference={() => navigate('reference')} /> : (
        <GuidedReplay start={savedStep} onStep={next => savePreference('llm-court-step', String(next))} />
      )}
      <RouteFocus route={`${screen}:${id ?? ''}`} pending={routeFocus} />
      </Suspense>
      </LoadBoundary>
      <footer><span>LLM COURT</span><span>EVIDENCE-GROUNDED CODE REVIEW</span></footer>
    </>
  )
}

createRoot(document.getElementById('root')!).render(<StrictMode><App /></StrictMode>)
