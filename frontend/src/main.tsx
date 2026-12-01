/**
 * Tomokun Frontend - Main Entry Point
 *
 * This module initializes the React application with StrictMode and renders
 * the main App component into the DOM.
 *
 * The application uses:
 * - React 19 with React DOM
 * - TypeScript for type safety
 * - Vite for development and build tooling
 *
 * @file Main entry point for the Tomokun frontend application
 */

import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./index.css";

ReactDOM.createRoot(
  document.getElementById("root")!,
).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
);
