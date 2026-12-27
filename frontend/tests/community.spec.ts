import { expect, test } from '@playwright/test'
import type { Page } from '@playwright/test'

test.skip(process.env.COURT_E2E_MULTI_USER !== '1', 'Requires the isolated browser Auth fixture and local worker.')

const realAccounts = process.env.COURT_E2E_REAL_SUPABASE === '1'

async function signIn(page: Page, name: string) {
  const prefix = name.startsWith('publisher-') ? 'ALICE' : 'BOB'
  const email = realAccounts ? process.env[`COURT_E2E_${prefix}_EMAIL`] : `${name}@example.test`
  const password = realAccounts ? process.env[`COURT_E2E_${prefix}_PASSWORD`] : 'local-browser-test'
  if (!email || !password) throw new Error('Two controlled login accounts must be injected into the test environment.')
  await page.goto('/#account')
  if (realAccounts) {
    let status = 0
    try {
      const location = new URL(page.url())
      const response = await page.request.post(new URL('/api/v1/account/login', location).href, {
        data: { email, password }, headers: { Origin: location.origin },
      })
      status = response.status()
    } catch { throw new Error('Controlled authentication request failed.') }
    expect(status).toBe(204)
    await page.reload()
  } else {
    await page.getByLabel('Email').fill(email)
    await page.getByLabel('Password').fill(password)
    await page.getByRole('button', { name: 'Sign in', exact: true }).click()
  }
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
    const privateCases = await outsider.request.get(new URL('/api/v1/my-cases', publicURL).href)
    expect((await privateCases.json() as { id: string }[]).some(item => item.id === caseId)).toBe(false)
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
    await visitor.getByLabel('Contribution type').selectOption('evidence')
    await reviewerTarget.selectOption(await reviewerTarget.getByRole('option', { name: /criterion ·/ }).first().getAttribute('value') ?? '')
    await visitor.getByLabel('Integer input').fill('18')
    await visitor.getByLabel('Supporting explanation').fill('The stated inclusive limit should accept 18.')
    await visitor.getByRole('button', { name: 'Submit contribution' }).click()
    await expect(visitor.getByText('The stated inclusive limit should accept 18.')).toBeVisible()

    await page.goto(`/#owner/${caseId}`)
    await page.getByText('Publication and community review', { exact: true }).click()
    await page.getByRole('button', { name: 'Load community review' }).click()
    await page.getByLabel('Review reason').fill('Open a bounded review.')
    await page.getByRole('button', { name: 'Record objection review' }).click()
    await expect(page.getByText('objection · UNDER_REVIEW')).toBeVisible()
    await page.getByRole('button', { name: 'Check against sealed evidence' }).click()
    await expect(page.getByText('evidence · CORROBORATED')).toBeVisible()
    await page.getByRole('button', { name: 'Make case private' }).click()
    await expect(page.getByText(/Public access withdrawn/)).toBeVisible()
    await visitor.reload()
    await expect(visitor.getByRole('alert')).toHaveText('Public case not found.')
    await visitor.goto(new URL('/#account', publicURL).href)
    const [session] = (await outsider.cookies()).filter(cookie => cookie.name === 'llm_court_account')
    expect(Boolean(session)).toBe(true)
    await visitor.getByRole('button', { name: 'Sign out' }).click()
    await expect(visitor.getByRole('heading', { name: 'Sign in by email' })).toBeVisible()
    const revoked = await outsider.request.get(new URL('/api/v1/account', publicURL).href, {
      headers: { Cookie: session.name + '=' + session.value },
    })
    expect(revoked.status()).toBe(401)
  } finally {
    await outsider.close()
  }
})

test('account settings keep registration closed and provider credentials write-only', async ({ page }) => {
  test.skip(realAccounts, 'This credential write fixture requires the mock-only application entry point.')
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

test('live preview lists exact owner-authorized payloads while execution is disabled', async ({ page }) => {
  test.skip(realAccounts, 'The synthetic credential fixture is for mocked integration only.')
  await signIn(page, `publisher-preview-${Date.now()}`)
  await page.getByText('Groq provider settings', { exact: true }).click()
  await page.getByLabel('Groq API key').fill('gsk_' + 'preview-fixture-placeholder')
  await page.getByLabel('Daily inference request budget').fill('10')
  await page.getByLabel('Daily inference token budget').fill('19840')
  await page.getByRole('button', { name: 'Save or replace credential' }).click()
  await expect(page.getByText('Provider settings saved.')).toBeVisible()
  await page.getByRole('button', { name: 'New investigation' }).click()
  await page.getByLabel('Candidate A').fill('def eligible(age):\n    return age < 18\n')
  await page.getByRole('button', { name: 'Review criterion' }).click()
  await page.getByText('Optional Groq advisory trial', { exact: true }).click()
  await page.getByRole('button', { name: 'Preview external disclosure' }).click()
  await expect(page.getByText(/10 requests · 19840 reserved tokens/)).toBeVisible()
  await expect(page.getByText('Account live inference is disabled on this server.')).toBeVisible()
  await expect(page.getByRole('button', { name: /Authorize disclosure/ })).toHaveCount(0)
  await page.getByText('Inspect exact outbound payloads', { exact: true }).click()
  await expect(page.locator('pre')).toContainText('def eligible(age)')
  await page.getByText('Inspect exact outbound payloads', { exact: true }).click()
  if (process.env.COURT_SCREENSHOTS) {
    for (const width of [1440, 1280, 768, 390]) {
      await page.setViewportSize({ width, height: 960 })
      for (const theme of ['dark', 'light']) {
        if (await page.locator('html').getAttribute('data-theme') !== theme) {
          await page.getByRole('button', { name: theme === 'light' ? 'Light theme' : 'Dark theme' }).click()
        }
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
        await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/live-preview-${width}-${theme}.png`, fullPage: true })
      }
    }
  }
})

test('canceling the native credential confirmation restores focus without dispatch', async ({ page }) => {
  test.skip(realAccounts, 'Uses controlled local account metadata and blocks any validation request.')
  await signIn(page, `settings-dialog-${Date.now()}`)
  let validationRequests = 0
  await page.route('**/account/providers/groq/validate', async route => {
    validationRequests++
    await route.abort()
  })
  await page.route('**/account/providers/groq', async route => {
    const response = await route.fetch()
    await route.fulfill({ response, json: { ...await response.json(), configured: true, metadata_validation_enabled: true } })
  })
  await page.reload()
  await page.getByText('Groq provider settings', { exact: true }).press('Enter')
  const button = page.getByRole('button', { name: 'Validate with Groq' })
  const dismissed = page.waitForEvent('dialog').then(async dialog => {
    expect(dialog.type()).toBe('confirm')
    expect(dialog.message()).toContain('zero inference tokens')
    await dialog.dismiss()
  })
  await Promise.all([dismissed, button.press('Enter')])
  await expect(button).toBeFocused()
  expect(validationRequests).toBe(0)
})
