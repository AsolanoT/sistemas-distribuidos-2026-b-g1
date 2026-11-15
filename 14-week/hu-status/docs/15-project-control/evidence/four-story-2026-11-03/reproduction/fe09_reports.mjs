// Private pre-publication verification. Real services and real browser; no request interception.
import { chromium, expect } from '@playwright/test'
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { readFileSync, writeFileSync } from 'node:fs'
const config = JSON.parse(readFileSync(process.env.FE09_CONFIG, 'utf8'))
const origin = config.origin
const tag = randomUUID().slice(0, 8)
const checks = []
let stage = 'setup', browser, limited = 0
const pause = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
const squash = (value) => value.replace(/\s/g, ' ')
const money = (cents) => squash(new Intl.NumberFormat('es-CO', { style: 'currency', currency: 'COP', minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(cents / 100))
const accepted = (response, statuses = [200]) => assert.ok(statuses.includes(response.status), 'Unexpected HTTP status: ' + response.status)
async function api(method, path, token, body, key) {
  const response = await fetch(origin + path, { method, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}), ...(key ? { 'Idempotency-Key': key } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) })
  return { status: response.status, json: await response.json().catch(() => null), headers: response.headers }
}
async function budget(attempt) {
  for (let i = 0; i < 4; i++) {
    const result = await attempt()
    if (result.status !== 429 || i === 3) return result
    limited++
    await pause(Math.min(Number(result.headers.get('retry-after')) || 60, 70) * 1000)
  }
}
async function login(email, password) {
  const response = await budget(() => api('POST', '/api/v1/auth/login', undefined, { email, password }))
  accepted(response)
  return response.json.accessToken
}
async function prepare() {
  const admin = { email: config.adminEmail, password: config.adminPassword }
  admin.token = await login(admin.email, admin.password)
  const people = { admin }
  for (const [name, role] of [['owner', 'SALESPERSON'], ['other', 'SALESPERSON'], ['inventory', 'INVENTORY']]) {
    const person = { email: `fe09-${name}-${tag}@example.test`, password: randomUUID() + randomUUID(), role }
    accepted(await api('POST', '/api/v1/auth/register', admin.token, { name: 'FE09 ' + name, ...person }, randomUUID()), [201])
    person.token = await login(person.email, person.password)
    people[name] = person
  }
  const category = await api('POST', '/api/v1/products/categories', admin.token, { name: 'FE09 ' + tag }, randomUUID())
  accepted(category, [201])
  const customer = await api('POST', '/api/v1/customers', admin.token, { name: 'FE09 customer ' + tag, identityDocument: 'FE09' + tag }, randomUUID())
  accepted(customer, [201])
  const sales = []
  for (const [person, priceCents, quantity] of [[people.owner, 12345, 2], [people.other, 23456, 3]]) {
    const product = await api('POST', '/api/v1/products', admin.token, { name: 'FE09 product ' + randomUUID().slice(0, 8), priceCents, categoryId: category.json.categoryId }, randomUUID())
    accepted(product, [201])
    const productId = product.json.productId
    accepted(await api('POST', `/api/v1/products/${productId}/stock-adjustments`, admin.token, { delta: 10, reason: 'FE09 real comparison' }, randomUUID()), [200, 201])
    const registered = await api('POST', '/api/v1/sagas/register-sale', person.token, { customerId: customer.json.customerId, lines: [{ productId, quantity }] }, randomUUID())
    accepted(registered, [200, 201])
    let saga
    for (let attempt = 0; attempt < 90; attempt++) {
      const read = await api('GET', '/api/v1/sagas/' + registered.json.sagaId, person.token)
      accepted(read); saga = read.json
      if (saga.status !== 'RUNNING') break
      await pause(1000)
    }
    assert.equal(saga.status, 'COMPLETED')
    const stored = await api('GET', '/api/v1/sales/' + saga.saleId, admin.token)
    accepted(stored); assert.equal(stored.json.totalCents, priceCents * quantity)
    sales.push({ productId, quantity, total: priceCents * quantity, day: stored.json.date.slice(0, 10) })
  }
  checks.push('real-register-login-and-two-owner-sales-via-workflow')
  return { people, sales }
}
const kinds = ['daily', 'monthly', 'top-products']
const tables = { daily: 'Totales diarios de ventas', monthly: 'Totales mensuales de ventas', 'top-products': 'Productos más vendidos' }
async function report(kind, token, query = '') {
  const response = await api('GET', `/api/v1/sales/reports/${kind}?page=1&limit=20${query}`, token)
  accepted(response); return response.json
}
async function signIn(page, person) {
  const response = await budget(async () => {
    await page.goto(origin + '/login')
    await page.getByLabel('Correo electrónico').fill(person.email)
    await page.getByLabel('Contraseña').fill(person.password)
    await expect(page.getByRole('button', { name: 'Volver a cargar el acceso' })).toHaveCount(0)
    await expect(page.getByRole('link', { name: 'Ir al inicio', exact: true })).toHaveCount(0)
    const [response] = await Promise.all([
      page.waitForResponse((r) => r.url().endsWith('/api/v1/auth/login') && r.request().method() === 'POST'),
      page.getByRole('button', { name: 'Iniciar sesión', exact: true }).click(),
    ])
    return { status: response.status(), headers: { get: (name) => response.headers()[name] } }
  })
  accepted(response); await expect(page).toHaveURL(origin + '/dashboard')
}
async function compareTable(page, kind, expected) {
  const table = page.getByRole('table', { name: tables[kind], exact: true })
  await expect(table).toBeVisible()
  const rows = table.locator('tbody tr')
  await expect(rows).toHaveCount(expected.data.length)
  for (const [index, row] of expected.data.entries()) {
    const cells = rows.nth(index).locator('td')
    if (kind === 'top-products') {
      await expect(cells.nth(0)).toContainText(row.productId)
      await expect(cells.nth(1)).toHaveText(String(row.totalQuantity))
      assert.equal(squash(await cells.nth(2).innerText()), money(row.totalRevenueCents))
    } else {
      await expect(cells.nth(0).locator('time')).toHaveAttribute('datetime', kind === 'daily' ? row.day : row.month)
      await expect(cells.nth(1)).toHaveText(String(row.saleCount))
      assert.equal(squash(await cells.nth(2).innerText()), money(kind === 'daily' ? row.dailyTotalCents : row.monthlyTotalCents))
    }
  }
}
async function checkPerson(person, role, selectedSales) {
  stage = role + '-api'
  const expected = {}
  for (const kind of kinds) expected[kind] = await report(kind, person.token)
  const total = selectedSales.reduce((sum, sale) => sum + sale.total, 0)
  assert.equal(expected.daily.data.reduce((sum, row) => sum + row.dailyTotalCents, 0), total)
  assert.equal(expected.monthly.data.reduce((sum, row) => sum + row.monthlyTotalCents, 0), total)
  assert.equal(expected.daily.data.reduce((sum, row) => sum + row.saleCount, 0), selectedSales.length)
  assert.deepEqual(expected['top-products'].data.map((r) => [r.productId, r.totalQuantity, r.totalRevenueCents]).sort(), selectedSales.map((s) => [s.productId, s.quantity, s.total]).sort())
  checks.push(role + '-real-api-totals-and-owner-scope')
  stage = role + '-browser'
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  try {
    const page = await context.newPage()
    await signIn(page, person)
    await expect(page.getByRole('heading', { name: role === 'admin' ? 'Resumen de ventas' : 'Tu contribución', exact: true })).toBeVisible()
    for (const [kind, title] of [['daily', 'Último día con ventas'], ['monthly', 'Mes más reciente'], ['top-products', 'Productos más vendidos']]) {
      const tile = page.getByRole('region', { name: title, exact: true })
      if (kind === 'top-products') {
        for (const row of expected[kind].data.slice(0, 3)) {
          await expect(tile).toContainText(row.productId)
          await expect(tile).toContainText(money(row.totalRevenueCents))
        }
      } else await expect(tile).toContainText(money(kind === 'daily' ? expected[kind].data[0].dailyTotalCents : expected[kind].data[0].monthlyTotalCents))
    }
    checks.push(role + '-dashboard-matches-real-api')
    for (const kind of kinds) {
      await page.goto(`${origin}/sales/reports/${kind}`)
      await compareTable(page, kind, expected[kind])
      const day = selectedSales[0].day
      await page.getByLabel('Desde', { exact: true }).fill(day)
      await page.getByLabel('Hasta', { exact: true }).fill(day)
      const answered = page.waitForResponse((r) => {
        const url = new URL(r.url())
        return url.pathname === `/api/v1/sales/reports/${kind}` && url.searchParams.get('from') === day && url.searchParams.get('to') === day
      })
      await page.getByRole('button', { name: 'Aplicar filtros', exact: true }).click()
      assert.equal((await answered).status(), 200)
      await compareTable(page, kind, await report(kind, person.token, `&from=${day}&to=${day}`))
      const future = new Date(Date.parse(day + 'T00:00:00Z') + 86400000).toISOString().slice(0, 10)
      await page.getByLabel('Desde', { exact: true }).fill(future)
      await page.getByLabel('Hasta', { exact: true }).fill(future)
      await page.getByRole('button', { name: 'Aplicar filtros', exact: true }).click()
      await expect(page.getByText('Ningún resultado coincide con estos filtros.', { exact: true })).toBeVisible()
      assert.equal((await report(kind, person.token, `&from=${future}&to=${future}`)).meta.total, 0)
      checks.push(role + '-' + kind + '-ui-api-utc-filter-empty')
    }
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true)
    checks.push(role + '-desktop-no-horizontal-page-scroll')
  } finally { await context.close() }
}
let outcome
try {
  const { people, sales } = await prepare()
  browser = await chromium.launch({ channel: 'chromium', headless: true })
  await checkPerson(people.admin, 'admin', sales)
  await checkPerson(people.owner, 'owner', sales.slice(0, 1))
  stage = 'inventory'
  for (const kind of kinds) accepted(await api('GET', '/api/v1/sales/reports/' + kind, people.inventory.token), [403])
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  try {
    const page = await context.newPage()
    let reportRequests = 0
    page.on('request', (request) => { if (new URL(request.url()).pathname.startsWith('/api/v1/sales/reports/')) reportRequests++ })
    await signIn(page, people.inventory)
    await expect(page.getByRole('heading', { name: 'Resumen de ventas', exact: true })).toHaveCount(0)
    await page.goto(origin + '/sales/reports/daily')
    await expect(page).toHaveURL(origin + '/dashboard')
    await pause(1000)
    assert.equal(reportRequests, 0)
    checks.push('inventory-api-403-ui-guard-no-report-request')
  } finally { await context.close() }
  outcome = { status: 'PASSED', checks, login_rate_limit_waits: limited, viewport: 'desktop-1440x900', registered_sales: 2, admin_total_cents: 95058, owner_total_cents: 24690 }
} catch (error) {
  // Only the fixed checkpoint is public. No exception, response, credentials or user text is exported.
  console.error('FE09 verification failed at checkpoint ' + stage)
  outcome = { status: 'FAILED', failed_stage: stage, checks, login_rate_limit_waits: limited }
  process.exitCode = 1
} finally {
  await browser?.close()
  writeFileSync(config.resultPath, JSON.stringify(outcome, null, 2))
}
