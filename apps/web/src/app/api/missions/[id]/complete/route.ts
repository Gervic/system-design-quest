import { proxyPost } from '@/lib/api/proxy';

export async function POST(_req: Request, { params }: { params: { id: string } }) {
  return proxyPost(params.id, (id) => `/missions/${id}/complete`);
}
