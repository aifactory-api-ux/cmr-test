import { Routes, Route, Navigate } from "react-router-dom";
import { useAuth } from "./hooks/useAuth";
import LoginPage from "./pages/LoginPage";
import ListaOportunidades from "./pages/ListaOportunidades";
import CrearOportunidad from "./pages/CrearOportunidad";
import DetalleOportunidad from "./pages/DetalleOportunidad";
import ChatIA from "./pages/ChatIA";
import OpportunityCreatePage from "./pages/OpportunityCreatePage";
import OpportunityEditPage from "./pages/OpportunityEditPage";

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        Cargando...
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
}

export default function App() {
  const { isAuthenticated, isLoading } = useAuth();

  if (isLoading) {
    return (
      <div
        style={{
          minHeight: "100vh",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        Cargando...
      </div>
    );
  }

  return (
    <Routes>
      <Route
        path="/login"
        element={isAuthenticated ? <Navigate to="/" replace /> : <LoginPage />}
      />
      <Route
        path="/"
        element={
          <ProtectedRoute>
            <ListaOportunidades />
          </ProtectedRoute>
        }
      />
      <Route
        path="/create-opportunity"
        element={
          <ProtectedRoute>
            <OpportunityCreatePage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/opportunities/new"
        element={
          <ProtectedRoute>
            <CrearOportunidad />
          </ProtectedRoute>
        }
      />
      <Route
        path="/opportunities/:id"
        element={
          <ProtectedRoute>
            <DetalleOportunidad />
          </ProtectedRoute>
        }
      />
      <Route
        path="/opportunities/:id/edit"
        element={
          <ProtectedRoute>
            <OpportunityEditPage />
          </ProtectedRoute>
        }
      />
      <Route
        path="/ai-chat"
        element={
          <ProtectedRoute>
            <ChatIA />
          </ProtectedRoute>
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
