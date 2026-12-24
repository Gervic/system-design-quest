import { answer, invalidBody, readObject } from '@/lib/auth/handlers';
import { backendForgotPassword, clientAddress } from '@/lib/auth/server';

export async function POST(request: Request) {
  const body = await readObject(request);
  if (typeof body?.email !== 'string') return invalidBody();
  // The backend answers the same for any address, and so do we.
  return answer(await backendForgotPassword(body.email, clientAddress(request)), 202);
}
