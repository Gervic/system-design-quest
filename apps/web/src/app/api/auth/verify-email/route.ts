import { answer, invalidBody, readObject } from '@/lib/auth/handlers';
import { backendVerifyEmail, clientAddress } from '@/lib/auth/server';

export async function POST(request: Request) {
  const body = await readObject(request);
  if (typeof body?.token !== 'string') return invalidBody();
  return answer(await backendVerifyEmail(body.token, clientAddress(request)));
}
