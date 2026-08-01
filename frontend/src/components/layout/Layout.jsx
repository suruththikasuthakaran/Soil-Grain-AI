import { useEffect } from 'react';
import { Outlet, useLocation } from 'react-router-dom';
import Footer from './Footer';
import Navbar from './Navbar';

/** Shared application shell for all routed pages. */
function Layout() {
  const location = useLocation();
  useEffect(() => {
    const pageName = { '/': 'Home', '/predict': 'Prediction', '/history': 'Prediction History', '/about': 'About', '/contact': 'Contact' }[location.pathname];
    document.title = pageName ? `${pageName} | Soil Grain AI` : 'Page not found | Soil Grain AI';
  }, [location.pathname]);
  return (
    <div className="app-shell flex min-h-screen flex-col overflow-x-hidden bg-transparent text-slate-100">
      <Navbar />
      <main id="main-content" tabIndex="-1" className="flex-1 px-4 py-8 focus:outline-none sm:px-6 lg:px-8">
        <Outlet />
      </main>
      <Footer />
    </div>
  );
}

export default Layout;
