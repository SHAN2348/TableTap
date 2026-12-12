import { BrowserRouter, Route, Routes } from 'react-router-dom'
import Menu from './pages/Menu'
import PinGate from './pages/PinGate'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/t/:qrToken" element={<PinGate />} />
        <Route path="/menu" element={<Menu />} />
        <Route
          path="*"
          element={<p className="p-6 text-center text-muted">Scan the QR code on your table to start.</p>}
        />
      </Routes>
    </BrowserRouter>
  )
}