import { answer, invalidBody, readObject } from '@/lib/auth/handlers';
import { backendResetPassword, clientAddress } from '@/lib/auth/server';

export async function POST(request: Request) {
  const body = await readObject(request);
  if (typeof body?.token !== 'string' || typeof body?.new_password !== 'string') return invalidBody();
  return answer(await backendResetPassword(body.token, body.new_password, clientAddress(request)));
}
