import { BrowserRouter, Route, Routes } from 'react-router-dom'
import { CartProvider } from './CartContext'
import Cart from './pages/Cart'
import KitchenLogin from './pages/KitchenLogin'
import KitchenScreen from './pages/KitchenScreen'
import Menu from './pages/Menu'
import OrderTracker from './pages/OrderTracker'
import OwnerDashboard from './pages/OwnerDashboard'
import OwnerLogin from './pages/OwnerLogin'
import OwnerMenu from './pages/OwnerMenu'
import OwnerQrSheet from './pages/OwnerQrSheet'
import PaymentResult from './pages/PaymentResult'
import PinGate from './pages/PinGate'

export default function App() {
  return (
    <CartProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/t/:qrToken" element={<PinGate />} />
          <Route path="/menu" element={<Menu />} />
          <Route path="/cart" element={<Cart />} />
          <Route path="/orders" element={<OrderTracker />} />
          <Route path="/payment-result" element={<PaymentResult />} />
          <Route path="/kitchen/login" element={<KitchenLogin />} />
          <Route path="/kitchen" element={<KitchenScreen />} />
          <Route path="/owner/login" element={<OwnerLogin />} />
          <Route path="/owner" element={<OwnerDashboard />} />
          <Route path="/owner/menu" element={<OwnerMenu />} />
          <Route path="/owner/qr" element={<OwnerQrSheet />} />
          <Route
            path="*"
            element={<p className="p-6 text-center text-muted">Scan the QR code on your table to start.</p>}
          />
        </Routes>
      </BrowserRouter>
    </CartProvider>
  )
}