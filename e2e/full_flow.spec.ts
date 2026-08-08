import { test, expect } from '@playwright/test';

test('full outreach flow', async ({ page }) => {
  await page.goto('http://localhost:5173');
  await expect(page.locator('h1')).toContainText('ReferralForge');
  await expect(page.getByText('Command Center')).toBeVisible();
  await page.getByRole('link', { name: 'Matches' }).click();
  await expect(page).toHaveURL(/matches/);
  await page.getByRole('link', { name: 'Review' }).click();
  await expect(page.getByText('Human Review Queue')).toBeVisible();
});