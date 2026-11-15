import { chromium, expect } from '@playwright/test'
import { readFileSync, writeFileSync } from 'node:fs'
const config = JSON.parse(readFileSync(process.env.QA_RECOVERY_CONFIG, 'utf8'))
let browser, stage = 'remote-interruption', result
try {
  browser = await chromium.launch({ channel: 'chromium', headless: true })
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  const page = await context.newPage()
  let interrupted = 0
  await page.route('**/remotes/auth/**', route => { interrupted++; return route.abort('failed') })
  await page.goto(config.origin + '/login')
  await expect(page.getByRole('button', { name: 'Reintentar acceso', exact: true })).toHaveCount(1)
  await expect(page.getByRole('link', { name: 'Ir al inicio', exact: true })).toHaveCount(1)
  if (!interrupted) throw new Error('Missing controlled interruption')
  await expect(page.getByLabel('Correo electrónico', { exact: true })).toHaveCount(0)
  stage = 'guarded-home'
  await page.getByRole('link', { name: 'Ir al inicio', exact: true }).click()
  await expect(page).toHaveURL(config.origin + '/login')
  await expect(page.getByRole('heading', { name: 'Panel', exact: true })).toHaveCount(0)
  stage = 'remote-recovery'
  await page.unroute('**/remotes/auth/**')
  await page.getByRole('button', { name: 'Reintentar acceso', exact: true }).click()
  await expect(page.getByLabel('Correo electrónico', { exact: true })).toHaveCount(1)
  await expect(page.getByRole('button', { name: 'Iniciar sesión', exact: true })).toHaveCount(1)
  await expect(page.getByRole('button', { name: 'Reintentar acceso', exact: true })).toHaveCount(0)
  await expect(page.getByRole('link', { name: 'Ir al inicio', exact: true })).toHaveCount(0)
  result = { status: 'PASSED', checks: ['controlled-auth-remote-network-loss-single-recovery-panel', 'home-action-respects-unauthenticated-guard', 'real-remote-retry-recovers-one-clean-login-form'], method: 'Real Host and Auth portal; controlled browser transport interruption, no fabricated response or container stop' }
} catch {
  result = { status: 'FAILED', stage }
} finally {
  if (browser) await browser.close()
  writeFileSync(config.resultPath, JSON.stringify(result))
}
if (result.status !== 'PASSED') process.exitCode = 1
