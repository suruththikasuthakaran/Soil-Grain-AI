import { Route, Routes } from 'react-router-dom';
import Layout from '@/components/layout/Layout';
import About from '@/pages/About';
import Contact from '@/pages/Contact';
import Home from '@/pages/Home';
import NotFound from '@/pages/NotFound';
import Prediction from '@/pages/Prediction';
import PredictionHistory from '@/pages/PredictionHistory';

/** Centralized client-side route definitions. */
function AppRoutes() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Home />} />
        <Route path="/predict" element={<Prediction />} />
        <Route path="/history" element={<PredictionHistory />} />
        <Route path="/about" element={<About />} />
        <Route path="/contact" element={<Contact />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}

export default AppRoutes;
