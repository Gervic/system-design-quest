import { useTranslations } from 'next-intl';
import type { ContentBlock } from '@/lib/api/types';

/** Renders lesson blocks as plain text (React escapes it), never as HTML. */
export function LessonContent({ blocks }: { blocks: ContentBlock[] }) {
  const t = useTranslations('learn.callout');
  return (
    <div className="space-y-4">
      {blocks.map((block, i) => {
        // Blocks have no stable id and the list is static, so the index is a safe key here.
        switch (block.type) {
          case 'heading':
            return (
              <h2 key={i} className="pt-2 text-xl font-semibold">
                {block.text}
              </h2>
            );
          case 'paragraph':
            return <p key={i}>{block.text}</p>;
          case 'list':
            return (
              <ol key={i} className="list-decimal space-y-1 pl-6">
                {block.items.map((item, j) => (
                  <li key={j}>{item}</li>
                ))}
              </ol>
            );
          case 'callout':
            return (
              <aside key={i} className="rounded-md border-l-4 border-brand bg-indigo-50 p-4">
                <p className="mb-1 text-sm font-bold text-brand-dark">{t(block.variant)}</p>
                <p>{block.text}</p>
              </aside>
            );
          case 'glossary':
            return (
              <dl key={i} className="rounded-md border border-slate-300 bg-white p-3">
                <dt className="font-semibold">{block.term}</dt>
                <dd className="text-slate-700">{block.definition}</dd>
              </dl>
            );
        }
      })}
    </div>
  );
}
