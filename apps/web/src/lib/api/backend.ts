import 'server-only';

/** Base URL of the FastAPI backend. Server-side only; never exposed to the browser. */
export const API_URL = (
  process.env.API_URL ??
  process.env.NEXT_PUBLIC_API_URL ??
  'http://localhost:8000'
).replace(/\/$/, '');

export const API_V1 = `${API_URL}/api/v1`;
