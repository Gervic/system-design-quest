import { expect, test } from '@playwright/test';

const unique = `${Date.now().toString(36)}pt`;

test('a learner can register and use the app in Brazilian Portuguese', async ({ page }) => {
  await page.goto('/en/register');
  await page.getByRole('link', { name: 'Português (Brasil)' }).click();
  await expect(page).toHaveURL(/\/pt-BR\/register/);
  await expect(page.getByRole('heading', { name: 'Crie sua conta' })).toBeVisible();

  await page.getByLabel('E-mail').fill(`e2e-${unique}@example.com`);
  await page.getByLabel('Nome de usuário').fill(`e2e_${unique}`);
  await page.getByLabel('Senha').fill('correct-horse-battery');
  await page.getByLabel('Idioma preferido').selectOption('pt-BR');
  await page.getByLabel('Quanto você conhece de tecnologia?').selectOption('beginner');
  await page.getByRole('button', { name: 'Criar conta' }).click();

  await expect(page).toHaveURL(/\/pt-BR\/dashboard/);
  await expect(page.getByRole('heading', { level: 1, name: /^Olá, / })).toBeVisible();

  // Lesson content comes localized from the backend.
  await page.goto('/pt-BR/learn');
  await expect(page.getByRole('link', { name: 'Cliente, Servidor e Banco de Dados' })).toBeVisible();
});

test('private pages redirect anonymous visitors to the localized login', async ({ page }) => {
  await page.goto('/pt-BR/dashboard');
  await expect(page).toHaveURL(/\/pt-BR\/login/);
  await expect(page.getByRole('heading', { name: 'Bem-vindo de volta' })).toBeVisible();
});
