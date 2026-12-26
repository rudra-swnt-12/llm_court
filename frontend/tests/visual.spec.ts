import { expect, test } from '@playwright/test'

test('desktop, laptop, tablet and mobile render in both themes', async ({ page }) => {
  for (const width of [1440, 1280, 768, 390]) {
    await page.setViewportSize({ width, height: 960 })
    for (const theme of ['dark', 'light']) {
      await page.goto('/')
      await page.evaluate(value => {
        localStorage.setItem('llm-court-theme', value)
        localStorage.removeItem('llm-court-step')
      }, theme)
      await page.reload()
      await expect(page.locator('html')).toHaveAttribute('data-theme', theme)
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
      if (process.env.COURT_SCREENSHOTS) {
        await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/landing-${width}-${theme}.png`, fullPage: true })
      }
      await page.getByRole('button', { name: 'Explore a guided trial' }).click()
      for (let i = 0; i < 4; i++) await page.getByRole('button', { name: 'Next step' }).click()
      await page.getByRole('button', { name: 'Evidence & run AST verifier' }).click()
      await expect(page.getByRole('row', { name: /18 true false.*mismatch/ })).toBeVisible()
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
      if (process.env.COURT_SCREENSHOTS) {
        await page.screenshot({ path: `${process.env.COURT_SCREENSHOTS}/replay-${width}-${theme}.png`, fullPage: true })
      }
    }
  }
})
