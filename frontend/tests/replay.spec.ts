import { expect, test } from '@playwright/test'

test('guide traces evidence, scopes the verdict, and resumes without an API', async ({ page }) => {
  const requests: string[] = []
  page.on('request', request => {
    if (request.url().includes('/api/') || !request.url().startsWith('http://127.0.0.1:42791/')) {
      requests.push(request.url())
    }
  })
  await page.goto('/')
  await expect(page.getByRole('heading', { name: 'Intelligence deserves scrutiny.' })).toBeVisible()
  await page.getByRole('button', { name: 'Explore a guided trial' }).click()
  await expect(page.getByRole('heading', { name: 'Read the requirement' })).toBeVisible()
  await expect(page.getByText('Boundary mismatch confirmed')).toHaveCount(0)
  const next = page.getByRole('button', { name: 'Next step' })
  for (let i = 0; i < 3; i++) await next.click()
  await expect(page.getByRole('row', { name: /18 true false.*mismatch/ })).toBeVisible()
  await next.click()
  await expect(page.getByRole('heading', { name: 'Revision required' })).toBeVisible()
  await page.getByRole('button', { name: 'Source location Line 2' }).click()
  await expect(page.getByText('return age < 18')).toBeVisible()
  await page.reload()
  await expect(page.getByRole('heading', { name: 'Trace the verdict' })).toBeVisible()
  for (let i = 0; i < 3; i++) await next.click()
  await expect(page.getByRole('heading', { name: 'Acquitted within scope' })).toBeVisible()
  await expect(page.getByText('NOT RUN')).toBeVisible()
  expect(requests).toEqual([])
})

test('mobile controls and theme remain usable by keyboard', async ({ page, browserName }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/')
  await page.keyboard.press(browserName === 'webkit' ? 'Alt+Tab' : 'Tab')
  await expect(page.getByRole('link', { name: 'Skip to content' })).toBeFocused()
  await page.getByRole('button', { name: 'Dark theme' }).press('Enter')
  await expect(page.locator('html')).toHaveAttribute('data-theme', 'dark')
  await page.getByRole('button', { name: 'Explore a guided trial' }).press('Enter')
  await expect(page.getByRole('heading', { name: 'Read the requirement' })).toBeVisible()
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(390)
})
