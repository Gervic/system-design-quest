'use client';

import { useTranslations } from 'next-intl';
import type { CatalogComponent } from '@/lib/builder/types';

type Props = { catalog: CatalogComponent[]; onAdd: (component: CatalogComponent) => void };

/** Click/keyboard friendly: every component is a real button, so no drag-and-drop is required. */
export function Palette({ catalog, onAdd }: Props) {
  const t = useTranslations('builder');
  const tc = useTranslations('builder.components');
  const categories = Array.from(new Set(catalog.map((c) => c.category)));
  return (
    <section aria-labelledby="palette-title" className="space-y-3">
      <h2 id="palette-title" className="font-semibold">
        {t('palette.title')}
      </h2>
      {categories.map((category) => (
        <ul key={category} className="space-y-1">
          {catalog
            .filter((c) => c.category === category)
            .map((c) => (
              <li key={c.type}>
                <button
                  type="button"
                  onClick={() => onAdd(c)}
                  aria-label={t('palette.add', { name: tc(`${c.type}.name`) })}
                  className="w-full rounded-md border border-slate-300 bg-white px-3 py-2 text-left text-sm hover:border-brand focus:outline-none focus-visible:ring-2 focus-visible:ring-brand"
                >
                  <span aria-hidden="true">+ </span>
                  {tc(`${c.type}.name`)}
                  {!c.simulated && <span className="block text-xs text-slate-600">{t('palette.visualOnly')}</span>}
                </button>
              </li>
            ))}
        </ul>
      ))}
    </section>
  );
}
