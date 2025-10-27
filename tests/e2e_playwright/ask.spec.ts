import { test, expect } from '@playwright/test';

test('answers with citations', async ({ request }) => {
  const res = await request.post('http://localhost:8080/ask', {
    data: { query: 'Show connections between OrgX and PersonY in 2024' }
  });
  expect(res.ok()).toBeTruthy();
  const data = await res.json();
  expect(data.answer).toBeTruthy();
  expect(Array.isArray(data.citations)).toBeTruthy();
});
