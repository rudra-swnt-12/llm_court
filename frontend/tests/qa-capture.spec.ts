import { expect, test } from '@playwright/test'

test('capture the connected public registry and signed-out account', async ({ page }) => {
  test.skip(process.env.COURT_E2E_MULTI_USER !== '1')
  for (const width of [1440, 1280, 768, 390]) {
    await page.setViewportSize({ width, height: 950 })
    for (const theme of ['dark', 'light']) {
      await page.goto('/#public')
      await page.evaluate(value => localStorage.setItem('llm-court-theme', value), theme)
      await page.reload()
      await expect(page.getByRole('heading', { name: 'Public Cases' })).toBeVisible()
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
      if (process.env.COURT_SCREENSHOTS) await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/registry-${width}-${theme}.png`, fullPage: true })
      await page.goto('/#account')
      await expect(page.getByRole('heading', { name: 'Sign in by email' })).toBeVisible()
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
      if (process.env.COURT_SCREENSHOTS) await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/signin-${width}-${theme}.png`, fullPage: true })
    }
  }
})
