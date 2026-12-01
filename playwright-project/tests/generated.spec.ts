import { test, expect } from '@playwright/test';

test('Valid Login Test', async ({ page }) => {
  await page.goto('https://practicetestautomation.com/practice-test-login/');

  await page.getByRole('textbox', { name: 'Username', exact: true }).fill('student');
  await page.getByRole('textbox', { name: 'Password', exact: true }).fill('Password123');
  await page.getByRole('button', { name: 'Submit', exact: true }).click();

  await expect(page).toHaveURL(/practicetestautomation\.com\/logged-in-successfully\//);
});