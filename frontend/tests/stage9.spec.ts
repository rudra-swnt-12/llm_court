import { expect, test } from '@playwright/test'

test('the recorded live Jury agrees across proceedings, timeline, execution graph and receipts', async ({ page }) => {
  const apiRequests: string[] = []
  page.on('request', request => {
    if (request.url().includes('/api/') || !request.url().startsWith('http://127.0.0.1:42791/')) apiRequests.push(request.url())
  })
  await page.goto('/#reference')
  await expect(page.getByText('Replay mode')).toBeVisible()
  await expect(page.getByText('Synthetic Jury path skipped.', { exact: true })).toBeVisible()
  const checkpoint = page.locator('.court-events li').filter({ hasText: 'Saved the jury stage checkpoint.' })
  await expect(checkpoint).toContainText('Local checkpoint')
  await expect(checkpoint).toContainText('Live Jury assessments completed · 6 of 6 in separate receipts.')
  const navigation = page.getByRole('navigation', { name: 'Investigation views' })
  await navigation.getByRole('button', { name: 'Graphs' }).click()
  const graph = page.getByRole('region', { name: 'Case graphs' })
  await expect(graph).toContainText('Synthetic Jury path skipped')
  await expect(graph).toContainText('Live Jury assessments completed · 6 of 6')
  await expect(graph).toContainText('8 nodes / 6 links')
  await expect(page.getByRole('button', { name: 'Zoom in' })).toBeVisible()
  await graph.getByText('Accessible node and relationship list').click()
  await graph.getByRole('button', { name: 'Jury', exact: true }).click()
  await expect(page.getByRole('complementary', { name: 'Context inspector' })).toContainText('Live Jury assessments completed · 6 of 6')
  await navigation.getByRole('button', { name: 'Receipts' }).click()
  await expect(page.getByText(/GPT-OSS framing slot includes a local rolling-rate wait/)).toBeVisible()
  await page.getByRole('button', { name: /jury-b-framing/ }).click()
  await expect(page.getByRole('complementary', { name: 'Context inspector' })).toContainText('C1 · abstain')
  await expect(page.getByRole('complementary', { name: 'Context inspector' })).toContainText('C2 · abstain')
  expect(apiRequests).toEqual([])
})

test('evidence, source and graph selection keep the same revision', async ({ page }) => {
  await page.goto('/#reference')
  const inspector = page.getByRole('complementary', { name: 'Context inspector' })
  await expect(inspector.getByRole('row', { name: '18 true false · Fail' })).toBeVisible()
  await expect(inspector.getByText('return n < 18')).toBeVisible()
  await page.getByRole('button', { name: 'REV-002 Repaired revision' }).click()
  await expect(inspector.getByRole('row', { name: '18 true true' })).toBeVisible()
  await expect(inspector.getByText('return n <= 18')).toBeVisible()
  await page.getByRole('button', { name: 'Graphs', exact: true }).click()
  await page.getByRole('button', { name: 'Revision Graph' }).click()
  const graph = page.getByRole('region', { name: 'Case graphs' })
  await graph.getByText('Accessible node and relationship list').click()
  await graph.getByRole('button', { name: '1 mismatch across 8 declared inputs. · REV-001' }).click()
  await expect(inspector.getByRole('row', { name: '18 true false · Fail' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'REV-001 Original candidate' })).toHaveAttribute('aria-pressed', 'true')
  await page.getByRole('button', { name: 'Argumentation Graph' }).click()
  await expect(graph.getByRole('button', { name: 'Declared integer boundary FAIL · REV-001', exact: true })).toBeVisible()
  await page.getByRole('button', { name: 'Knowledge Graph' }).click()
  await expect(graph.getByRole('button', { name: 'RequiredBoundaryEvidence', exact: true })).toBeVisible()
})

test('reference and editorial screens fit the approved widths in both themes', async ({ page }) => {
  for (const width of [1440, 1280, 768, 390]) {
    await page.setViewportSize({ width, height: 920 })
    for (const theme of ['dark', 'light']) {
      await page.goto('/')
      await page.evaluate(value => {
        localStorage.setItem('llm-court-landing-theme', value)
        localStorage.setItem('llm-court-theme', value)
      }, theme)
      await page.reload()
      await expect(page.locator('html')).toHaveAttribute('data-theme', theme)
      await expect(page.getByRole('heading', { name: 'Intelligence deserves scrutiny.' })).toBeVisible()
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
      await page.getByRole('button', { name: 'Independent assessments' }).click()
      await expect(page.getByText(/blinded Jury receives candidate aliases/)).toBeVisible()
      if (process.env.COURT_STAGE9_SCREENSHOTS) {
        await page.getByRole('button', { name: 'Verified evidence', exact: true }).click()
        await page.screenshot({ path: `${process.env.COURT_STAGE9_SCREENSHOTS}/landing-${width}-${theme}.png`, fullPage: true })
      }
      await page.getByRole('button', { name: 'Inspect the recorded trial' }).click()
      await expect(page.getByRole('heading', { name: 'Judicial proceedings' })).toBeVisible()
      expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBe(width)
      if (process.env.COURT_STAGE9_SCREENSHOTS) {
        await page.screenshot({ path: `${process.env.COURT_STAGE9_SCREENSHOTS}/workspace-${width}-${theme}.png`, fullPage: width === 390 })
        if (width === 1440 || width === 390) {
          await page.getByRole('button', { name: 'Graphs', exact: true }).click()
          for (const graph of ['Execution', 'Knowledge', 'Argumentation', 'Revision']) {
            await page.getByRole('button', { name: `${graph} Graph` }).click()
            await expect(page.getByRole('button', { name: 'Zoom in' })).toBeVisible()
            await page.waitForFunction(() => Boolean(document.querySelector('.network-canvas canvas')))
            await page.getByRole('region', { name: 'Case graphs' }).screenshot({ path: `${process.env.COURT_STAGE9_SCREENSHOTS}/${graph.toLowerCase()}-${width}-${theme}.png` })
          }
        }
      }
    }
  }
})

test('the main Stage 9 surfaces pass automated WCAG 2.2 AA rules', async ({ page }) => {
  const { default: AxeBuilder } = await import('@axe-core/playwright')
  for (const route of ['/', '/#reference']) {
    await page.goto(route)
    for (const theme of ['light', 'dark']) {
      await page.evaluate(value => {
        localStorage.setItem('llm-court-landing-theme', value)
        localStorage.setItem('llm-court-theme', value)
      }, theme)
      await page.reload()
      await expect(page.locator('html')).toHaveAttribute('data-theme', theme)
      if (route.includes('reference')) {
        await page.getByRole('button', { name: 'Graphs', exact: true }).click()
        await page.getByText('Accessible node and relationship list').click()
      } else {
        await expect(page.getByRole('heading', { name: 'Intelligence deserves scrutiny.' })).toBeVisible()
      }
      const result = await new AxeBuilder({ page }).withTags(['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']).analyze()
      expect(result.violations.map(({ id, nodes }) => ({ id, nodes: nodes.map(node => node.target) }))).toEqual([])
    }
  }
})

test('mobile keyboard focus follows evidence and returns to the initiating gate', async ({ page, browserName }) => {
  await page.setViewportSize({ width: 390, height: 844 })
  await page.emulateMedia({ reducedMotion: 'reduce' })
  await page.goto('/#reference')
  await expect(page.getByRole('heading', { name: 'Judicial proceedings' })).toBeVisible()
  await page.keyboard.press(browserName === 'webkit' ? 'Alt+Tab' : 'Tab')
  const skip = page.getByRole('link', { name: 'Skip to content' })
  await expect(skip).toBeFocused()
  await page.keyboard.press('Enter')
  await expect(page.getByRole('main')).toBeFocused()
  expect(new URL(page.url()).hash).toBe('#reference')
  const gate = page.getByRole('button', { name: 'Declared integer boundary FAIL' })
  await gate.focus()
  await page.keyboard.press('Enter')
  const inspector = page.getByRole('complementary', { name: 'Context inspector' })
  await expect(inspector).toBeFocused()
  await expect(inspector.getByRole('row', { name: '18 true false · Fail' })).toBeVisible()
  await expect(inspector).toMatchAriaSnapshot(`
    - complementary "Context inspector":
      - heading "Declared boundary" [level=3]
      - link "Inspect source line 2 ↓"
      - table "Independent observations"
  `)
  await inspector.getByRole('link', { name: 'Inspect source line 2' }).press('Enter')
  await expect(page.locator('#reference-source')).toBeFocused()
  await inspector.getByRole('button', { name: 'Return to dossier' }).press('Enter')
  await expect(gate).toBeFocused()
  expect(await page.evaluate(() => matchMedia('(prefers-reduced-motion: reduce)').matches)).toBe(true)
  expect(await page.evaluate(() => parseFloat(getComputedStyle(document.querySelector('.gate-action')!).animationDuration))).toBeLessThan(.001)
})

test('graph search, keyboard relationships and viewport zoom preserve the recorded revision', async ({ page }) => {
  await page.goto('/#reference')
  await page.getByRole('button', { name: 'Graphs', exact: true }).press('Enter')
  await page.getByRole('button', { name: 'Knowledge Graph' }).press('Enter')
  const graph = page.getByRole('region', { name: 'Case graphs' })
  const search = graph.getByRole('searchbox', { name: 'Find graph nodes' })
  await search.fill('unavailable finding')
  await expect(graph.getByRole('status').filter({ hasText: 'No matching nodes' })).toBeVisible()
  await search.fill('functional')
  await expect(graph.getByRole('status').filter({ hasText: '1 matching node' })).toBeVisible()
  await graph.getByRole('button', { name: 'FunctionalBoundary' }).press('Enter')
  await expect(page.getByRole('complementary', { name: 'Context inspector' })).toContainText('FunctionalBoundary')
  await page.getByRole('button', { name: 'Revision Graph' }).press('Enter')
  await expect(search).toHaveValue('')
  const initial = await graph.locator('.network-canvas').screenshot()
  await graph.getByRole('button', { name: 'Zoom in' }).press('Enter')
  expect((await graph.locator('.network-canvas').screenshot()).equals(initial)).toBe(false)
  await graph.getByRole('button', { name: 'Fit', exact: true }).press('Enter')
  await graph.getByText('Accessible node and relationship list').press('Enter')
  const lineage = graph.getByRole('button', { name: /REV-001 → REV-002 · revised as/ })
  await lineage.press('Enter')
  const relationship = graph.getByRole('region', { name: 'Selected relationship' })
  await expect(relationship).toBeFocused()
  await expect(relationship).toContainText('revised as')
  await relationship.getByRole('button', { name: 'Return to relationship list' }).press('Enter')
  await expect(lineage).toBeFocused()
  await relationship.getByRole('button', { name: 'REV-002', exact: true }).press('Enter')
  await expect(page.getByRole('button', { name: 'REV-002 Repaired revision' })).toHaveAttribute('aria-pressed', 'true')
  await expect(page.getByRole('complementary', { name: 'Context inspector' })).toContainText('return n <= 18')
})
