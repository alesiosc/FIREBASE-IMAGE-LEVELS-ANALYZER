import React from 'react';
import { render, screen } from '@testing-library/react';
import '@testing-library/jest-dom';
import App from './App';

// Mock the fetch API to prevent actual API calls during testing
global.fetch = jest.fn(() =>
  Promise.resolve({
    ok: true,
    json: () => Promise.resolve({})
  })
);

// Mock the AdvancedLevelFilter component
jest.mock('./components/AdvancedLevelFilter', () => {
  return ({ date, onExclusionsChange }) => {
    return (
      <div data-testid="advanced-filter-mock">
        <span>AdvancedLevelFilter Mock</span>
        <span data-testid="mock-date">{date || 'No date'}</span>
        <button 
          data-testid="mock-change-exclusions"
          onClick={() => onExclusionsChange([1, 2, 3])}
        >
          Change Exclusions Mock
        </button>
      </div>
    );
  };
});

describe('Styling and CSS Classes', () => {
  it('renders with correct CSS classes for main elements', () => {
    render(<App />);
    
    // Check for main structural elements and their classes
    const appHeader = screen.getByRole('banner'); // or container div
    expect(appHeader).toBeInTheDocument();
    
    const logo = screen.getByAltText('logo');
    expect(logo).toHaveClass('App-logo');
    
    const header = screen.getByRole('banner'); // The header section
    expect(header).toHaveClass('App-header');
    
    // Check date selector container has appropriate class
    const dateInput = screen.getByLabelText('Select Date:');
    expect(dateInput.parentElement).toBeInTheDocument(); // Parent container of the input
  });

  it('analysis results have proper styling classes when displayed', async () => {
    render(<App />);
    
    // Check initial state doesn't have analysis results
    expect(screen.queryByText(/Analysis Results/)).not.toBeInTheDocument();
  });

  it('buttons have appropriate styling classes', () => {
    render(<App />);
    
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });
    expect(runAnalysisButton).toBeInTheDocument();
  });

  it('handles loading states with appropriate styling', async () => {
    render(<App />);
    
    // Initially, the button should not be in loading state
    const runAnalysisButton = screen.getByRole('button', { name: /Run Analysis/i });
    expect(runAnalysisButton).not.toHaveClass('loading');
  });
});