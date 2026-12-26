import { expect, test } from '@playwright/test'
import type { Page } from '@playwright/test'

test.skip(process.env.COURT_E2E_MULTI_USER !== '1', 'Requires the isolated browser Auth fixture and local worker.')

async function signIn(page: Page, name: string) {
  await page.goto('/#account')
  await page.getByLabel('Email').fill(`${name}@example.test`)
  await page.getByLabel('Password').fill('local-browser-test')
  await page.getByRole('button', { name: 'Sign in', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'My Cases' })).toBeVisible()
}

test('isolates cases and unlocks Human Jury after independent submission', async ({ page, browser }) => {
  const alias = Date.now()
  const title = 'Inclusive boundary review'
  await signIn(page, `publisher-${alias}`)
  await page.getByRole('button', { name: 'New investigation' }).click()
  await expect(page.getByText('Account session active')).toBeVisible()
  await page.getByLabel('Candidate A').fill('def eligible(age):\n    return age < 18\n')
  await page.getByRole('button', { name: 'Review criterion' }).click()
  await page.getByRole('button', { name: 'Confirm and queue' }).click()
  await expect(page.getByRole('heading', { name: 'Verification completed' })).toBeVisible({ timeout: 12000 })
  await page.getByText('Publication and community review', { exact: true }).click()
  await page.getByLabel('Public title').fill(title)
  await page.getByRole('button', { name: 'Preview public case' }).click()
  await expect(page.getByRole('heading', { name: 'Public preview' })).toBeVisible()
  await page.getByRole('button', { name: 'Confirm publication' }).click()
  await expect(page.getByText('Case is now public.')).toBeVisible()
  await page.getByRole('link', { name: 'Open public case' }).click()
  await expect(page.getByRole('heading', { name: title })).toBeVisible()
  const publicURL = page.url()
  const caseId = publicURL.split('/').at(-1)
  const target = page.getByLabel('Target entity')
  const criterion = target.getByRole('option', { name: /criterion ·/ }).first()
  await target.selectOption(await criterion.getAttribute('value') ?? '')
  await expect(page.getByText('Assessment round 1')).toBeVisible()
  await page.getByLabel('Human assessment').selectOption('OBJECT')
  await page.getByLabel('Supporting explanation').fill('Publisher review of the inclusive limit.')
  await page.getByRole('button', { name: 'Submit contribution' }).click()
  await expect(page.getByText('Publisher review of the inclusive limit.')).toBeVisible()

  const outsider = await browser.newContext()
  try {
    const visitor = await outsider.newPage()
    await visitor.goto(publicURL)
    await expect(visitor.getByRole('heading', { name: title })).toBeVisible()
    await expect(visitor.getByRole('button', { name: 'Sign in to participate' })).toBeVisible()
    await expect(visitor.getByText('Publisher review of the inclusive limit.')).toHaveCount(0)
    expect((await outsider.request.get(new URL(`/api/v1/cases/${caseId}`, publicURL).href)).status()).toBe(401)
    await signIn(visitor, `reviewer-${alias}`)
    await expect(visitor.getByText('No matching cases.')).toBeVisible()
    expect((await outsider.request.get(new URL(`/api/v1/cases/${caseId}`, publicURL).href)).status()).toBe(404)
    await visitor.goto(publicURL)
    const reviewerTarget = visitor.getByLabel('Target entity')
    await reviewerTarget.selectOption(await reviewerTarget.getByRole('option', { name: /criterion ·/ }).first().getAttribute('value') ?? '')
    await visitor.getByLabel('Human assessment').selectOption('ABSTAIN')
    await visitor.getByLabel('Supporting explanation').fill('Independent reviewer abstains pending more evidence.')
    await visitor.getByRole('button', { name: 'Submit contribution' }).click()
    await expect(visitor.getByText('Publisher review of the inclusive limit.')).toBeVisible()
    await visitor.getByRole('button', { name: 'Argument graph', exact: true }).click()
    const entities = visitor.getByLabel('Argument entities')
    const assessment = entities.getByRole('option', { name: /human_assessment/ }).first()
    await entities.selectOption(await assessment.getAttribute('value') ?? '')
    if (process.env.COURT_SCREENSHOTS) {
      for (const width of [1440, 1280, 768, 390]) {
        await visitor.setViewportSize({ width, height: 960 })
        for (const theme of ['dark', 'light']) {
          if (await visitor.locator('html').getAttribute('data-theme') !== theme) {
            await visitor.getByRole('button', { name: theme === 'light' ? 'Light theme' : 'Dark theme' }).click()
          }
          expect(await visitor.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
          await visitor.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/community-${width}-${theme}.png`, fullPage: true })
        }
      }
    }
    await visitor.getByLabel('Contribution type').selectOption('objections')
    await reviewerTarget.selectOption(await reviewerTarget.getByRole('option', { name: /criterion ·/ }).first().getAttribute('value') ?? '')
    await visitor.getByLabel('Supporting explanation').fill('Review the scope before applying the criterion elsewhere.')
    await visitor.getByRole('button', { name: 'Submit contribution' }).click()
    await expect(visitor.getByText('Review the scope before applying the criterion elsewhere.')).toBeVisible()

    await page.goto(`/#owner/${caseId}`)
    await page.getByText('Publication and community review', { exact: true }).click()
    await page.getByRole('button', { name: 'Load community review' }).click()
    await page.getByLabel('Review reason').fill('Open a bounded review.')
    await page.getByRole('button', { name: 'Record objection review' }).click()
    await expect(page.getByText('objection · UNDER_REVIEW')).toBeVisible()
    await page.getByRole('button', { name: 'Make case private' }).click()
    await expect(page.getByText(/Public access withdrawn/)).toBeVisible()
    await visitor.reload()
    await expect(visitor.getByRole('alert')).toHaveText('Public case not found.')
  } finally {
    await outsider.close()
  }
})

test('account settings keep registration closed and provider credentials write-only', async ({ page }) => {
  await page.goto('/#account')
  await page.getByRole('button', { name: 'Create an account' }).click()
  await page.getByLabel('Email').fill('register@example.test')
  await page.getByLabel('Password').fill('local-browser-test')
  await page.getByRole('button', { name: 'Register', exact: true }).click()
  await expect(page.getByRole('alert')).toHaveText('Registration is currently closed.')
  await page.getByRole('button', { name: 'Use an existing account' }).click()
  await page.getByLabel('Email').fill(`settings-${Date.now()}@example.test`)
  await page.getByLabel('Password').fill('local-browser-test')
  await page.getByRole('button', { name: 'Sign in', exact: true }).click()
  await page.getByText('Groq provider settings', { exact: true }).click()
  const fake = 'gsk_' + 'browser-test-placeholder'
  const [saved] = await Promise.all([
    page.waitForResponse(response => response.url().endsWith('/account/providers/groq') && response.request().method() === 'PUT'),
    page.getByLabel('Groq API key').fill(fake).then(() => page.getByRole('button', { name: 'Save or replace credential' }).click()),
  ])
  expect(saved.status()).toBe(200)
  expect(await saved.text()).not.toContain(fake)
  await expect(page.getByLabel('Groq API key')).toHaveValue('')
  await expect(page.getByText(/Credential configured/)).toBeVisible()
  if (process.env.COURT_SCREENSHOTS) {
    await page.setViewportSize({ width: 1440, height: 960 })
    await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/community-account-1440.png`, fullPage: true })
  }
  await page.getByRole('button', { name: 'Remove credential' }).click()
  await expect(page.getByText(/No credential configured/)).toBeVisible()
  await page.getByRole('button', { name: 'Sign out' }).click()
  await expect(page.getByRole('heading', { name: 'Sign in by email' })).toBeVisible()
})
