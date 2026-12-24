import { screen } from '@testing-library/react';
import { LessonContent } from '@/components/LessonContent';
import type { ContentBlock } from '@/lib/api/types';
import { renderWithIntl } from './helpers';

const blocks: ContentBlock[] = [
  { type: 'heading', text: 'Three roles' },
  { type: 'paragraph', text: 'Intro text' },
  { type: 'glossary', term: 'Client', definition: 'Asks for things' },
  { type: 'callout', variant: 'analogy', text: 'Like a restaurant' },
  { type: 'list', items: ['First', 'Second'] },
];

describe('LessonContent', () => {
  it('renders each block type semantically', () => {
    renderWithIntl(<LessonContent blocks={blocks} />);
    expect(screen.getByRole('heading', { name: 'Three roles' })).toBeInTheDocument();
    expect(screen.getByText('Client').tagName).toBe('DT');
    expect(screen.getByText('Asks for things').tagName).toBe('DD');
    expect(screen.getAllByRole('listitem')).toHaveLength(2);
    expect(screen.getByText('Analogy')).toBeInTheDocument(); // callout label is text, not just styling
  });

  it('translates callout labels', () => {
    renderWithIntl(<LessonContent blocks={blocks} />, 'pt-BR');
    expect(screen.getByText('Analogia')).toBeInTheDocument();
  });

  it('never renders lesson text as HTML', () => {
    const { container } = renderWithIntl(
      <LessonContent blocks={[{ type: 'paragraph', text: '<img src=x onerror=alert(1)>' }]} />,
    );
    expect(container.querySelector('img')).toBeNull();
    expect(screen.getByText('<img src=x onerror=alert(1)>')).toBeInTheDocument();
  });
});
