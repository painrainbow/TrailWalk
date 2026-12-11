import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import Onboarding from "./pages/Onboarding";
import Dashboard from "./pages/Dashboard";
import LogPage from "./pages/LogPage";
import MapPage from "./pages/MapPage";

import AuthPage from "./pages/AuthPage";
import { getToken } from "./api/client";
import type { ReactNode } from "react";

function Protected({ children }: { children: ReactNode }) {
  return getToken() ? children : <Navigate to="/login" replace />;
}

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<AuthPage />} />
        <Route path="/" element={<Protected><Onboarding /></Protected>} />
        <Route path="/dashboard" element={<Protected><Dashboard /></Protected>} />
        <Route path="/log" element={<Protected><LogPage /></Protected>} />
        <Route path="/map" element={<Protected><MapPage /></Protected>} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
