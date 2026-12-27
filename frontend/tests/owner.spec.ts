import { expect, test } from '@playwright/test'
import type { Page } from '@playwright/test'

const token = process.env.COURT_E2E_OWNER_TOKEN
const original = 'def eligible(age):\n    return age < 18\n'
const corrected = 'def eligible(age):\n    return age <= 18\n'

test.skip(!token, 'Owner browser tests require a running API and worker.')

async function enter(page: Page, mode: string) {
  await page.goto('/')
  await page.getByRole('button', { name: 'Investigate', exact: true }).click()
  await page.getByLabel('Owner token').fill(token!)
  await page.getByLabel('Mode').selectOption(mode)
}

async function run(page: Page) {
  await page.getByRole('button', { name: 'Review criterion' }).click()
  await expect(page.getByRole('heading', { name: 'Awaiting criteria confirmation' })).toBeVisible()
  await page.getByRole('button', { name: 'Confirm and queue' }).click()
  await expect(page.getByRole('heading', { name: 'Verification completed' })).toBeVisible({ timeout: 12_000 })
}

test('owner generates and reports a scoped boundary implementation', async ({ page }) => {
  await enter(page, 'GENERATE')
  await run(page)
  await expect(page.getByRole('heading', { name: 'REV-001 · ACQUITTED' })).toBeVisible()
  const [report] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('button', { name: 'Export engineering report' }).click(),
  ])
  expect(report.suggestedFilename()).toMatch(/^llm-court-.+\.txt$/)
})

test('owner audits original source and reviews a selected policy', async ({ page }) => {
  await enter(page, 'AUDIT')
  await page.getByLabel('Candidate A').fill(original)
  await run(page)
  await expect(page.getByRole('heading', { name: 'REV-001 · GUILTY REVISION REQUIRED' })).toBeVisible()
  await page.getByText('Source and content hash').click()
  await expect(page.getByRole('region', { name: 'Case proceedings' }).locator('pre')).toHaveText(original)
  await expect(page.getByRole('complementary', { name: 'Context inspector' }).getByText('return age < 18')).toBeVisible()

  await page.getByRole('button', { name: 'Start another case' }).click()
  await page.getByLabel('Mode').selectOption('POLICY_REVIEW')
  await page.getByLabel('Candidate A').fill(original)
  await run(page)
  await expect(page.getByText('Policy scope boundary-function/v1')).toBeVisible()
  await expect(page.getByText('Single side-effect-free comparison', { exact: true })).toBeVisible()
})

test('owner repairs a verified defect and exports the patch', async ({ page }) => {
  await enter(page, 'REPAIR')
  await page.getByLabel('Candidate A').fill(original)
  await run(page)
  await expect(page.getByRole('heading', { name: 'REV-002 · ACQUITTED' })).toBeVisible()
  await page.getByText('Repair patch', { exact: true }).click()
  const [patch] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('button', { name: 'Download patch' }).click(),
  ])
  expect(patch.suggestedFilename()).toBe('llm-court-repair.patch')
})

test('owner compares candidates with the same confirmed criterion', async ({ page }) => {
  await enter(page, 'COMPARE')
  await page.getByLabel('Candidate A').fill(original)
  await page.getByLabel('Candidate B').fill(corrected)
  await run(page)
  await expect(page.getByText('One candidate passed the declared checks')).toBeVisible()
  await expect(page.getByRole('heading', { name: 'REV-002 · ACQUITTED' })).toBeVisible()
  if (process.env.COURT_SCREENSHOTS) {
    for (const width of [1440, 1280, 768, 390]) {
      await page.setViewportSize({ width, height: 960 })
      for (const theme of ['dark', 'light']) {
        if (await page.locator('html').getAttribute('data-theme') !== theme) {
          await page.getByRole('button', { name: theme === 'light' ? 'Light theme' : 'Dark theme' }).click()
        }
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
        await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/owner-${width}-${theme}.png`, fullPage: true })
      }
    }
  }
})

test('owner appeals a criterion and preserves the original outcome', async ({ page }) => {
  await enter(page, 'AUDIT')
  await page.getByLabel('Candidate A').fill(original)
  await run(page)
  await page.getByText('Appeal the confirmed criterion').click()
  await page.getByLabel('Corrected upper limit').fill('17')
  await page.getByLabel('Reason', { exact: true }).fill('The requirement applies through age 17.')
  await page.getByRole('button', { name: 'Open appeal' }).click()
  await expect(page.getByRole('heading', { name: 'Awaiting criteria confirmation' })).toBeVisible()
  await page.getByRole('button', { name: 'Confirm and queue' }).click()
  await expect(page.getByRole('heading', { name: 'REV-001 · ACQUITTED' })).toBeVisible({ timeout: 12_000 })
  await page.getByRole('button', { name: 'Show original verdict' }).click()
  await expect(page.getByText('Original outcome: GUILTY REVISION REQUIRED')).toBeVisible()
})

test('owner inspects a repository archive and links evidence to a selected file', async ({ page }) => {
  await enter(page, 'AUDIT')
  await page.getByText('Inspect a repository ZIP').click()
  await page.getByLabel('Repository archive').setInputFiles('tests/fixtures/boundary-repository.zip')
  await page.getByLabel('File to investigate').selectOption('src/boundary.py')
  await expect(page.getByText('eligible · line 1')).toBeVisible()
  await run(page)
  await expect(page.getByRole('heading', { name: 'REV-001 · GUILTY REVISION REQUIRED' })).toBeVisible()
  await expect(page.getByText('src/boundary.py', { exact: true })).toBeVisible()
})

test('owner inspects all five offline intelligence mechanisms in a sealed repair trial', async ({ page }) => {
  await enter(page, 'REPAIR')
  await page.getByLabel('Candidate A').fill(original)
  await page.getByLabel('Include synthetic blinded deliberation').check()
  await run(page)
  const panel = page.getByRole('region', { name: 'Investigation intelligence' })
  await expect(panel).toBeVisible()
  await panel.getByText('Execution activity', { exact: true }).click()
  await expect(panel.getByText('Locked synthetic assessments.', { exact: false })).toBeVisible()
  await panel.getByText('Lex knowledge and precedents', { exact: true }).click()
  await expect(panel.getByText('appliesPolicy · RequiredBoundaryEvidence · owl-rl')).toBeVisible()
  await panel.getByText('Policy derivation and symbolic check').click()
  await expect(panel.getByText('REFUTED · counterexample at 18')).toBeVisible()
  await panel.getByText('Arguments and objections').click()
  await expect(panel.getByText('presentation_sensitivity · independently_verified')).toBeVisible()
  await panel.getByText('Blinded comparisons and reliability').click()
  await expect(panel.getByText(/1 presentation flip and 0 unchanged-input flips across 4 pairs/)).toBeVisible()
  await panel.getByLabel('Active intelligence revision').selectOption('REV-002')
  await expect(panel.getByText('PROVED', { exact: true })).toBeVisible()
  await page.getByText('Offline research results', { exact: true }).click()
  const [researchSummary] = await Promise.all([
    page.waitForResponse(response => new URL(response.url()).pathname === '/api/v1/research/offline', { timeout: 15_000 }),
    page.getByRole('button', { name: 'Load aggregate results' }).click(),
  ])
  expect(researchSummary.status(), 'The authenticated offline summary should load').toBe(200)
  await expect(page.getByText(/integrated offline · 12\/12 scoped outcomes/)).toBeVisible()
  const [exported] = await Promise.all([
    page.waitForEvent('download'),
    page.getByRole('link', { name: 'Download redacted JSON' }).click(),
  ])
  expect(exported.suggestedFilename()).toMatch(/^llm-court-.+\.json$/)
  if (process.env.COURT_SCREENSHOTS) {
    for (const width of [1440, 1280, 768, 390]) {
      await page.setViewportSize({ width, height: 960 })
      for (const theme of ['dark', 'light']) {
        if (await page.locator('html').getAttribute('data-theme') !== theme) {
          await page.getByRole('button', { name: theme === 'light' ? 'Light theme' : 'Dark theme' }).click()
        }
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
        await page.evaluate(() => window.scrollTo(0, 0))
        await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/intelligence-${width}-${theme}.png` })
        if (width === 1440 || width === 390) {
          await panel.getByText('Policy derivation and symbolic check').scrollIntoViewIfNeeded()
          await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/intelligence-detail-${width}-${theme}.png` })
        }
      }
    }
  }
})

test('owner can replay retained stage events over the bounded follow stream', async ({ page }) => {
  await enter(page, 'AUDIT')
  await page.getByLabel('Candidate A').fill(original)
  await run(page)
  const caseLabel = await page.getByText(/^CASE /).textContent()
  // The page and API share the owner-session cookie.
  const caseId = caseLabel?.trim().split(' ').at(-1)
  const response = await page.request.get(`/api/v1/cases/${caseId}/events?follow=true`, {
    headers: { 'Last-Event-ID': '2' },
  })
  expect(response.ok()).toBeTruthy()
  const stream = await response.text()
  expect(stream).toContain('event: trial.started')
  expect(stream).toContain('event: trial.prepared')
  expect(stream).toContain('event: trial.completed')
  expect(stream).not.toContain('event: criteria.confirmed')
})

test('owner confirms multiple criteria and files an objection against retained evidence', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 960 })
  await enter(page, 'AUDIT')
  await page.getByLabel('Trial profile').selectOption('custom')
  await page.getByLabel('Advisory call cap').fill('2')
  await page.getByLabel('Candidate A').fill(corrected)
  await page.getByRole('button', { name: 'Add criterion' }).click()
  await run(page)
  await expect(page.getByRole('heading', { name: /GUILTY REVISION REQUIRED/ })).toBeVisible()
  await page.getByText('Typed relationship and filing records', { exact: true }).click()
  await page.getByRole('button', { name: 'Load graph and filings' }).click()
  await page.getByLabel('Referenced item').selectOption('evidence|REV-001:C2:boundary')
  await page.getByLabel('Owner statement').fill('Review the supplemental criterion source.')
  await page.getByRole('button', { name: 'File statement' }).click()
  await expect(page.getByText('objection · Review the supplemental criterion source.')).toBeVisible()
  await expect(page.getByRole('heading', { name: /GUILTY REVISION REQUIRED/ })).toBeVisible()
  await page.getByText('Retained trial timeline', { exact: true }).click()
  await expect(page.getByText('Saved the examiner stage checkpoint.')).toBeVisible()
  if (process.env.COURT_SCREENSHOTS) {
    await page.evaluate(() => window.scrollTo(0, 0))
    await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/readiness-owner-1440.png` })
  }
})
