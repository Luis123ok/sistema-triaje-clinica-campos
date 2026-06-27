import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import RutaProtegida from "./components/RutaProtegida";
import Login from "./pages/Login";
import Registro from "./pages/Registro";
import Triaje from "./pages/Triaje";
import Historial from "./pages/Historial";
import Resultados from "./pages/Resultados";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/registro" element={<Registro />} />
          <Route
            path="/triaje"
            element={
              <RutaProtegida>
                <Triaje />
              </RutaProtegida>
            }
          />
          <Route
            path="/historial"
            element={
              <RutaProtegida>
                <Historial />
              </RutaProtegida>
            }
          />
          <Route
            path="/resultados"
            element={
              <RutaProtegida>
                <Resultados />
              </RutaProtegida>
            }
          />
          <Route path="*" element={<Navigate to="/triaje" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}
