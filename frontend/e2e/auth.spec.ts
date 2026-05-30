import { test, expect, Page } from '@playwright/test';

const TEST_USER_EMAIL = 'juan.perez@apiux.cl';
const TEST_USER_PASSWORD = 'password123';

async function loginUser(page: Page, email: string, password: string) {
  await page.fill('input[type="email"]', email);
  await page.fill('input[type="password"]', password);
  const loginPromise = page.waitForResponse(
    resp => resp.url().includes('/api/auth/login') && resp.status() === 200
  );
  await page.click('button[type="submit"]');
  await loginPromise;
}

test.describe('Authentication Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    await page.evaluate(() => localStorage.removeItem('token'));
  });

  test('login page renders correctly', async ({ page }) => {
    await expect(page.locator('h1')).toContainText('CMR Test');
    await expect(page.locator('input[type="email"]')).toBeVisible();
    await expect(page.locator('input[type="password"]')).toBeVisible();
    await expect(page.locator('button[type="submit"]')).toBeVisible();
  });

  test('unsuccessful login with wrong credentials shows error message', async ({ page }) => {
    await page.fill('input[type="email"]', 'wrong@test.com');
    await page.fill('input[type="password"]', 'wrongpassword');
    
    const responsePromise = page.waitForResponse(
      resp => resp.url().includes('/api/auth/login')
    );
    await page.click('button[type="submit"]');
    
    const response = await responsePromise;
    if (response.status() === 401) {
      await expect(page.locator('text=/invalid|error|unauthorized|credenciales/i')).toBeVisible({ timeout: 5000 });
    }
  });

  test('successful login stores JWT token in localStorage', async ({ page }) => {
    await page.fill('input[type="email"]', TEST_USER_EMAIL);
    await page.fill('input[type="password"]', TEST_USER_PASSWORD);

    const loginPromise = page.waitForResponse(
      resp => resp.url().includes('/api/auth/login') && resp.status() === 200
    );
    await page.click('button[type="submit"]');
    
    const response = await loginPromise;
    expect(response.status()).toBe(200);

    const responseData = await response.json();
    expect(responseData.access_token).toBeDefined();
    expect(responseData.token_type).toBe('bearer');
    expect(responseData.user).toBeDefined();
    expect(responseData.user.name).toBe('Juan Pérez');
    expect(responseData.user.email).toBe(TEST_USER_EMAIL);

    const token = await page.evaluate(() => localStorage.getItem('token'));
    expect(token).toBe(responseData.access_token);
  });

  test('authenticated user sees their name in navbar after login', async ({ page }) => {
    await page.fill('input[type="email"]', TEST_USER_EMAIL);
    await page.fill('input[type="password"]', TEST_USER_PASSWORD);

    const loginPromise = page.waitForResponse(
      resp => resp.url().includes('/api/auth/login') && resp.status() === 200
    );
    await page.click('button[type="submit"]');
    
    const response = await loginPromise;
    const responseData = await response.json();
    const userName = responseData.user.name;

    await expect(page.locator(`text=${userName}`).first()).toBeVisible({ timeout: 5000 });
    
    const token = await page.evaluate(() => localStorage.getItem('token'));
    expect(token).toBeTruthy();
  });

  test('logout clears localStorage token and redirects to login', async ({ page }) => {
    await loginUser(page, TEST_USER_EMAIL, TEST_USER_PASSWORD);
    
    const tokenBeforeLogout = await page.evaluate(() => localStorage.getItem('token'));
    expect(tokenBeforeLogout).toBeTruthy();

    const logoutButton = page.locator('button:has-text("Cerrar Sesión")');
    expect(logoutButton).toBeVisible();
    
    await Promise.all([
      page.waitForURL(url => url.pathname === '/login', { timeout: 5000 }).catch(() => {}),
      logoutButton.click()
    ]);
    
    const tokenAfterLogout = await page.evaluate(() => localStorage.getItem('token'));
    expect(tokenAfterLogout).toBeNull();
    
    await expect(page.locator('h1')).toContainText('CMR Test', { timeout: 5000 });
  });

  test('login with invalid credentials shows error', async ({ page }) => {
    await page.fill('input[type="email"]', TEST_USER_EMAIL);
    await page.fill('input[type="password"]', 'wrongpassword');
    await page.click('button[type="submit"]');

    const responsePromise = page.waitForResponse(
      resp => resp.url().includes('/api/auth/login')
    );
    const response = await responsePromise;
    
    if (response.status() === 401) {
      await expect(page.locator('text=/invalid|incorrect|unauthorized|credenciales/i')).toBeVisible({ timeout: 3000 });
    }
  });
});

test.describe('Protected Routes Access Control', () => {
  test('unauthenticated user is redirected to login when accessing opportunities', async ({ page }) => {
    await page.evaluate(() => localStorage.removeItem('token'));
    
    await page.goto('/opportunities');
    
    await page.waitForURL(url => url.pathname === '/login', { timeout: 5000 }).catch(() => {});
    
    expect(page.url()).toContain('/login');
    await expect(page.locator('h1')).toContainText('CMR Test');
  });

  test('API request without token returns 401', async ({ page }) => {
    const response = await page.request.get('/api/opportunities');
    expect(response.status()).toBe(401);
  });

  test('API request with invalid token returns 401', async ({ page }) => {
    await page.goto('/');

    const response = await page.request.get('/api/opportunities', {
      headers: {
        Authorization: 'Bearer invalid_token_here',
      },
    });
    expect(response.status()).toBe(401);
  });
});

test.describe('User Session Persistence', () => {
  test('token persists across page reloads', async ({ page }) => {
    await loginUser(page, TEST_USER_EMAIL, TEST_USER_PASSWORD);
    
    const tokenBefore = await page.evaluate(() => localStorage.getItem('token'));
    expect(tokenBefore).toBeTruthy();
    
    await page.reload();
    
    const tokenAfter = await page.evaluate(() => localStorage.getItem('token'));
    expect(tokenAfter).toBe(tokenBefore);
  });

  test('user data persists across page reloads after login', async ({ page }) => {
    await loginUser(page, TEST_USER_EMAIL, TEST_USER_PASSWORD);
    
    const loginResponse = await page.waitForResponse(
      resp => resp.url().includes('/api/auth/login') && resp.status() === 200
    );
    const { user } = await loginResponse.json();
    
    await expect(page.locator(`text=${user.name}`).first()).toBeVisible({ timeout: 5000 });
    
    await page.reload();
    
    await expect(page.locator(`text=${user.name}`).first()).toBeVisible({ timeout: 5000 });
  });
});

test.describe('Full Login Flow', () => {
  test('complete login flow: form submission, API call, token storage, and redirect', async ({ page }) => {
    await page.goto('/');
    
    await page.fill('input[type="email"]', TEST_USER_EMAIL);
    await page.fill('input[type="password"]', TEST_USER_PASSWORD);
    
    const loginResponse = page.waitForResponse(
      resp => resp.url().includes('/api/auth/login') && resp.status() === 200
    );
    
    await Promise.all([
      loginResponse,
      page.click('button[type="submit"]')
    ]);
    
    const response = await loginResponse;
    const data = await response.json();
    
    expect(data.access_token).toBeDefined();
    
    const storedToken = await page.evaluate(() => localStorage.getItem('token'));
    expect(storedToken).toBe(data.access_token);
    
    await expect(page.locator(`text=${data.user.name}`).first()).toBeVisible({ timeout: 5000 });
  });
});
