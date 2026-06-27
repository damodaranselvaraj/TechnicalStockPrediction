/**
 * Main Application Entry Point
 * 
 * Initializes the React application and renders the root App component.
 * Imports AWS CloudScape global styles for consistent UI theming.
 * 
 * This file configures:
 * - React 18 root rendering
 * - Strict mode for development warnings
 * - CloudScape Design System global styles
 * 
 * Implements: Task 11.2 (Configure main entry point)
 */

import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App.tsx'
import '@cloudscape-design/global-styles/index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)
