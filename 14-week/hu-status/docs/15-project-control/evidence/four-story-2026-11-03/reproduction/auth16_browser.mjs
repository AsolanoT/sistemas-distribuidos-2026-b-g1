// Private test driver. All successes come from the real owned services.
// Controlled faults only drop a committed response or omit a credential for one real request.
import { chromium, expect } from '@playwright/test'
import assert from 'node:assert/strict'
import { randomUUID } from 'node:crypto'
import { readFileSync, writeFileSync } from 'node:fs'
const config = JSON.parse(readFileSync(process.env.AUTH16_CONFIG, 'utf8'))
const origin = config.origin
const checks = [], screenshots = {}
let stage = 'fixture', browser, waits = 0
const delay = (ms) => new Promise((resolve) => setTimeout(resolve, ms))
const uuid = () => randomUUID()
const accepted = (value, allowed = [200]) => assert.ok(allowed.includes(value.status), 'Unexpected status')
async function api(method, path, token, body, key) {
  const response = await fetch(origin + path, { method, headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: 'Bearer ' + token } : {}), ...(key ? { 'Idempotency-Key': key } : {}) }, body: body === undefined ? undefined : JSON.stringify(body) })
  return { status: response.status, json: await response.json().catch(() => null), headers: response.headers }
}
async function budget(attempt) {
  for (let count = 0; count < 4; count++) {
    const answer = await attempt()
    if (answer.status !== 429 || count === 3) return answer
    waits++
    await delay(Math.min(Number(answer.headers.get('retry-after')) || 60, 70) * 1000)
  }
}
async function tokenFor(person) {
  const answer = await budget(() => api('POST', '/api/v1/auth/login', undefined, { email: person.email, password: person.password }))
  accepted(answer); return answer.json.accessToken
}
async function signIn(page, person) {
  const answer = await budget(async () => {
    await page.goto(origin + '/login')
    await page.getByLabel('Correo electrónico', { exact: true }).fill(person.email)
    await page.getByLabel('Contraseña', { exact: true }).fill(person.password)
    const [response] = await Promise.all([
      page.waitForResponse((r) => r.url().endsWith('/api/v1/auth/login') && r.request().method() === 'POST'),
      page.getByRole('button', { name: 'Iniciar sesión', exact: true }).click(),
    ])
    return { status: response.status(), headers: { get: (key) => response.headers()[key] } }
  })
  accepted(answer); await expect(page).toHaveURL(origin + '/dashboard')
}
const person = (label, role = 'SALESPERSON') => ({ name: 'AUTH16 ' + label, email: `auth16-${label}-${uuid().slice(0, 8)}@example.test`, password: uuid() + uuid(), role })
const pathOf = (request) => new URL(request.url()).pathname
const isRegistration = (request) => pathOf(request) === '/api/v1/auth/register' && request.method() === 'POST'
async function fillCreation(page, value) {
  await page.getByLabel('Nombre completo', { exact: true }).fill(value.name)
  await page.getByLabel('Correo electrónico', { exact: true }).fill(value.email)
  await page.getByLabel('Contraseña', { exact: true }).fill(value.password)
  await page.getByLabel('Rol', { exact: true }).selectOption(value.role)
}
async function findUser(page, id) {
  await page.getByLabel('ID de usuario', { exact: true }).fill(id)
  const answered = page.waitForResponse((r) => pathOf(r.request()) === '/api/v1/auth/users/' + id && r.request().method() === 'GET')
  await page.getByRole('button', { name: 'Buscar', exact: true }).click()
  return answered
}
let outcome
try {
  const admin = { email: config.adminEmail, password: config.adminPassword }
  const adminToken = await tokenFor(admin)
  const inventory = person('inventory', 'INVENTORY')
  const registeredInventory = await api('POST', '/api/v1/auth/register', adminToken, inventory, uuid())
  accepted(registeredInventory, [201]); inventory.id = registeredInventory.json.userId
  browser = await chromium.launch({ channel: 'chromium', headless: true })
  const context = await browser.newContext({ viewport: { width: 1440, height: 900 } })
  const page = await context.newPage()
  const posted = [], readPaths = []
  page.on('request', (request) => {
    if (isRegistration(request)) posted.push({ key: request.headers()['idempotency-key'], body: JSON.parse(request.postData()) })
    if (request.method() === 'GET' && pathOf(request).startsWith('/api/v1/auth/users/')) readPaths.push(pathOf(request))
  })
  stage = 'admin-open'
  await signIn(page, admin)
  await page.getByRole('link', { name: 'Usuarios', exact: true }).click()
  await expect(page).toHaveURL(origin + '/users')
  await expect(page.getByLabel('Nombre completo', { exact: true })).toBeVisible()
  checks.push('admin-actual-host-menu-and-federated-user-form')
  await page.getByLabel('Nombre completo', { exact: true }).focus()
  for (const label of ['Correo electrónico', 'Contraseña', 'Rol']) {
    await page.keyboard.press('Tab')
    await expect(page.getByLabel(label, { exact: true })).toBeFocused()
  }
  await page.keyboard.press('Tab')
  await expect(page.getByRole('button', { name: 'Crear usuario', exact: true })).toBeFocused()
  assert.ok(await page.getByRole('button', { name: 'Crear usuario', exact: true }).evaluate((element) => getComputedStyle(element).outlineStyle !== 'none'))
  checks.push('keyboard-form-order-and-visible-focus')
  stage = 'create-and-login'
  const createdPerson = person('browser')
  await fillCreation(page, createdPerson)
  const answered = page.waitForResponse((r) => isRegistration(r.request()))
  await page.getByRole('button', { name: 'Crear usuario', exact: true }).dblclick()
  const created = await answered
  assert.equal(created.status(), 201)
  const safe = await created.json(); createdPerson.id = safe.userId
  assert.ok(safe.userId)
  await expect(page.getByText(safe.userId, { exact: true }).first()).toBeVisible()
  await expect(page.getByLabel('Contraseña', { exact: true })).toHaveValue('')
  assert.equal(posted.length, 1)
  assert.deepEqual(Object.keys(posted[0].body).sort(), ['email', 'name', 'password', 'role'])
  assert.ok(posted[0].key)
  const stored = await api('GET', '/api/v1/auth/users/' + safe.userId, adminToken)
  accepted(stored)
  assert.equal(stored.json.email, createdPerson.email)
  assert.equal(stored.json.role, createdPerson.role)
  createdPerson.token = await tokenFor(createdPerson)
  checks.push('real-browser-201-single-post-safe-profile-persisted-and-new-user-login')
  stage = 'lookup'
  assert.equal((await findUser(page, safe.userId)).status(), 200)
  await expect(page.getByText(safe.userId, { exact: true }).last()).toBeVisible()
  checks.push('known-id-lookup-real-api-200')
  assert.equal((await findUser(page, uuid())).status(), 404)
  await expect(page.getByText('No se encontró ningún usuario con ese ID.', { exact: true })).toBeVisible()
  checks.push('unknown-id-real-api-404-empty-state')
  const previousReads = readPaths.length
  await page.getByLabel('ID de usuario', { exact: true }).fill('invalid-id')
  await page.getByRole('button', { name: 'Buscar', exact: true }).click()
  await delay(300)
  assert.equal(readPaths.length, previousReads)
  checks.push('invalid-id-blocked-before-http')
  stage = 'duplicate-field-error'
  await page.goto(origin + '/users')
  await fillCreation(page, { ...person('duplicate'), email: createdPerson.email })
  const duplicateAnswer = page.waitForResponse((r) => isRegistration(r.request()))
  await page.getByRole('button', { name: 'Crear usuario', exact: true }).click()
  assert.equal((await duplicateAnswer).status(), 422)
  await expect(page.getByLabel('Correo electrónico', { exact: true })).toHaveAttribute('aria-invalid', 'true')
  await expect(page.getByText('Ya existe un usuario registrado con este correo.', { exact: true })).toBeVisible()
  checks.push('real-422-duplicate-email-accessible-field-error')
  stage = 'ambiguous-commit-and-retry'
  await page.goto(origin + '/users')
  const uncertain = person('lost-response')
  let dropped = false, committedId
  await page.route('**/api/v1/auth/register', async (route) => {
    if (!dropped) {
      dropped = true
      const response = await route.fetch()
      assert.equal(response.status(), 201)
      committedId = (await response.json()).userId
      await route.abort('connectionfailed')
    } else await route.continue()
  })
  await fillCreation(page, uncertain)
  const start = posted.length
  await page.getByRole('button', { name: 'Crear usuario', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Reintentar', exact: true })).toBeVisible()
  assert.ok(committedId)
  await expect(page.getByLabel('Nombre completo', { exact: true })).toBeDisabled()
  await expect(page.getByLabel('Correo electrónico', { exact: true })).toBeDisabled()
  checks.push('controlled-response-loss-after-real-201-locks-original-intention')
  stage = 'service-token-route-isolation'
  await page.getByRole('link', { name: 'Tokens de servicio', exact: true }).click()
  await expect(page).toHaveURL(origin + '/service-tokens')
  await expect(page.getByText('Esta función aún no está disponible.', { exact: true })).toBeVisible()
  await expect(page.getByLabel('Nombre completo', { exact: true })).toHaveCount(0)
  await page.getByRole('link', { name: 'Usuarios', exact: true }).click()
  await expect(page.getByRole('button', { name: 'Reintentar', exact: true })).toBeVisible()
  checks.push('spa-service-tokens-remain-unavailable-and-users-remount-retains-intention')
  stage = 'same-key-explicit-retry'
  const replayAnswer = page.waitForResponse((r) => isRegistration(r.request()))
  await page.getByRole('button', { name: 'Reintentar', exact: true }).click()
  const replay = await replayAnswer
  assert.equal(replay.status(), 200)
  assert.equal((await replay.json()).userId, committedId)
  assert.equal(posted.length, start + 2)
  assert.equal(posted[start].key, posted[start + 1].key)
  assert.deepEqual(posted[start].body, posted[start + 1].body)
  await expect(page.getByText(committedId, { exact: true }).first()).toBeVisible()
  await expect(page.getByLabel('Contraseña', { exact: true })).toHaveValue('')
  await page.unroute('**/api/v1/auth/register')
  accepted(await api('GET', '/api/v1/auth/users/' + committedId, adminToken))
  await tokenFor(uncertain)
  checks.push('real-200-replay-same-key-exact-body-original-user-and-successful-login')
  stage = 'desktop-and-responsive'
  assert.ok(await page.locator('.create-user').evaluate((element) => parseFloat(getComputedStyle(element).paddingLeft)) >= 16)
  const createBox = await page.locator('.create-user').boundingBox()
  const lookupBox = await page.locator('.user-lookup').boundingBox()
  assert.ok(createBox && lookupBox && createBox.x < lookupBox.x && Math.abs(createBox.y - lookupBox.y) < 1)
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true)
  screenshots.users_desktop = (await page.screenshot({ fullPage: true })).toString('base64')
  await page.setViewportSize({ width: 375, height: 812 })
  assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), true)
  screenshots.users_narrow = (await page.screenshot({ fullPage: true })).toString('base64')
  await page.setViewportSize({ width: 1440, height: 900 })
  checks.push('desktop-1440-and-responsive-375-no-horizontal-page-scroll')
  checks.push('desktop-two-panel-layout-with-resolved-host-spacing-token')
  stage = 'unauthorized-users'
  inventory.token = await tokenFor(inventory)
  for (const member of [createdPerson, inventory]) {
    accepted(await api('GET', '/api/v1/auth/users/' + safe.userId, member.token), [403])
    accepted(await api('POST', '/api/v1/auth/register', member.token, person('denied'), uuid()), [403])
    const deniedContext = await browser.newContext({ viewport: { width: 1440, height: 900 } })
    const deniedPage = await deniedContext.newPage()
    let calls = 0
    deniedPage.on('request', (request) => { if (isRegistration(request) || pathOf(request).startsWith('/api/v1/auth/users/')) calls++ })
    await signIn(deniedPage, member)
    await deniedPage.goto(origin + '/users')
    await expect(deniedPage).toHaveURL(origin + '/dashboard')
    await expect(deniedPage.getByLabel('Nombre completo', { exact: true })).toHaveCount(0)
    await delay(300); assert.equal(calls, 0)
    await deniedContext.close()
  }
  checks.push('salesperson-inventory-real-api-403-direct-navigation-no-form-or-request')
  stage = 'protected-401-session-loss'
  await page.goto(origin + '/users')
  let omitted = false
  await page.route('**/api/v1/auth/users/*', async (route) => {
    if (omitted) return route.continue()
    omitted = true
    const headers = { ...route.request().headers() }
    delete headers.authorization
    await route.continue({ headers })
  })
  assert.equal((await findUser(page, safe.userId)).status(), 401)
  await expect(page).toHaveURL(/\/login/)
  await expect(page.getByLabel('Nombre completo', { exact: true })).toHaveCount(0)
  const stoppedReads = readPaths.length
  await delay(1000); assert.equal(readPaths.length, stoppedReads)
  checks.push('controlled-missing-credential-real-gateway-401-clears-shared-session-no-retry-loop')
  await context.close()
  outcome = { status: 'PASSED', checks, screenshots, browser: 'chromium', desktop: '1440x900', controlled_faults: ['drop-response-after-real-commit', 'omit-credential-on-one-real-protected-request'], login_rate_limit_waits: waits }
} catch (error) {
  const line = /infra-acceptance\.mjs:(\d+)/.exec(String(error?.stack))?.[1]
  console.error('AUTH16 failed at checkpoint ' + stage + '; line ' + (line || 'unknown'))
  outcome = { status: 'FAILED', stage, source_line: line ? Number(line) : null, checks, login_rate_limit_waits: waits }
  process.exitCode = 1
} finally {
  await browser?.close()
  writeFileSync(config.resultPath, JSON.stringify(outcome, null, 2))
}
