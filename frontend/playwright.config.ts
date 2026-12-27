import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: './tests',
  use: {
    baseURL: 'http://127.0.0.1:42791',
    browserName: process.env.PLAYWRIGHT_BROWSER === 'firefox' ? 'firefox' : process.env.PLAYWRIGHT_BROWSER === 'webkit' ? 'webkit' : 'chromium',
    channel: process.env.PLAYWRIGHT_BROWSER_CHANNEL,
  },
  webServer: {
    command: 'npm run dev -- --host 127.0.0.1 --port 42791 --strictPort',
    url: 'http://127.0.0.1:42791',
    reuseExistingServer: false,
  },
})
