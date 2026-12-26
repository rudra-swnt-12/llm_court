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
  await expect(page.locator('pre')).toHaveText(original)

  await page.getByRole('button', { name: 'Start another case' }).click()
  await page.getByLabel('Mode').selectOption('POLICY_REVIEW')
  await page.getByLabel('Candidate A').fill(original)
  await run(page)
  await expect(page.getByText('Policy scope boundary-function/v1')).toBeVisible()
  await expect(page.getByText('Single side-effect-free comparison')).toBeVisible()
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
