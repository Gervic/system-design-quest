import { render, screen } from '@testing-library/react';
import { XpBar } from '@/components/XpBar';

describe('XpBar', () => {
  it('exposes its value to assistive technology and as text', () => {
    render(<XpBar value={90} max={100} label="Progress to the next level" />);
    const bar = screen.getByRole('progressbar', { name: 'Progress to the next level' });
    expect(bar).toHaveAttribute('aria-valuenow', '90');
    expect(bar).toHaveAttribute('aria-valuemax', '100');
    expect(screen.getByText('90 / 100 XP')).toBeInTheDocument();
  });

  it('clamps the visual width', () => {
    const { container } = render(<XpBar value={500} max={100} label="x" />);
    expect((container.querySelector('[style]') as HTMLElement).style.width).toBe('100%');
  });
});
