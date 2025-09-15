import React from 'react';
import { render, screen } from '@testing-library/react';
import AdvancedLevelFilter from './AdvancedLevelFilter';

// Mock the fetch API
global.fetch = jest.fn(() =>
  Promise.resolve({
    json: () => Promise.resolve([]),
    ok: true,
  })
);

describe('AdvancedLevelFilter', () => {
  test('renders without crashing', () => {
    render(<AdvancedLevelFilter date="2023-10-27" onExclusionsChange={jest.fn()} />);
    expect(screen.getByText('Advanced Level Filter')).toBeInTheDocument();
  });

  test('shows message when no date is provided', () => {
    render(<AdvancedLevelFilter date="" onExclusionsChange={jest.fn()} />);
    expect(screen.getByText('Please select a date to load levels for filtering.')).toBeInTheDocument();
  });
});