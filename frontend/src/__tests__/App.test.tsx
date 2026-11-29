import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import { ScoreBadge } from '../components/ScoreBadge';
import { I18nProvider } from '../contexts/I18nContext';
import { AuthProvider } from '../contexts/AuthContext';
import { MemoryRouter } from 'react-router-dom';
import { LoginPage } from '../pages/LoginPage';

describe('InternMatch AI UI Components', () => {
  it('renders ScoreBadge with high score styling', () => {
    render(<ScoreBadge score={84} />);
    expect(screen.getByText('84% Match')).toBeInTheDocument();
  });

  it('renders LoginPage form inputs and submit button', () => {
    render(
      <I18nProvider>
        <AuthProvider>
          <MemoryRouter>
            <LoginPage />
          </MemoryRouter>
        </AuthProvider>
      </I18nProvider>
    );
    expect(screen.getByText('Sign in to your account')).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Sign In' })).toBeInTheDocument();
  });
});
