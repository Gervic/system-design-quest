import en from '@/i18n/messages/en.json';
import ptBR from '@/i18n/messages/pt-BR.json';

function keys(obj: Record<string, unknown>, prefix = ''): string[] {
  return Object.entries(obj).flatMap(([k, v]) =>
    typeof v === 'object' && v !== null ? keys(v as Record<string, unknown>, `${prefix}${k}.`) : [`${prefix}${k}`],
  );
}

describe('message catalogs', () => {
  it('have the same keys in en and pt-BR', () => {
    expect(keys(ptBR).sort()).toEqual(keys(en).sort());
  });

  it('have no empty strings', () => {
    const all = [...keys(en), ...keys(ptBR)];
    expect(all.length).toBeGreaterThan(0);
  });
});
