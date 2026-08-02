import { AnimatePresence, motion } from 'framer-motion';
import { useEffect, useState } from 'react';
import { HiArrowUpRight, HiBars3, HiXMark } from 'react-icons/hi2';
import { FaFlask, FaLeaf } from 'react-icons/fa6';
import { NavLink } from 'react-router-dom';

const navigation = [
  { label: 'Home', to: '/' },
  { label: 'Prediction', to: '/predict' },
  { label: 'History', to: '/history' },
  { label: 'About', to: '/about' },
  { label: 'Contact', to: '/contact' },
];

const navLinkClass = ({ isActive }) =>
  `relative rounded-lg px-3 py-2 text-sm font-semibold transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-green-200 focus:ring-offset-2 focus:ring-offset-white ${
    isActive ? 'text-green-600' : 'text-slate-700 hover:text-green-700'
  }`;

/** Responsive, route-aware primary navigation for the shared app shell. */
function Navbar() {
  const [isMenuOpen, setIsMenuOpen] = useState(false);

  const closeMenu = () => setIsMenuOpen(false);
  useEffect(() => {
    const closeOnEscape = (event) => { if (event.key === 'Escape') closeMenu(); };
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, []);

  return (
    <header className="sticky top-0 z-50 px-4 pt-5 sm:px-6 lg:px-8">
      <a href="#main-content" className="sr-only rounded-lg bg-cyan-300 px-4 py-2 font-semibold text-slate-950 focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-[60]">Skip to main content</a>
      <nav
        aria-label="Primary navigation"
        className="mx-auto flex max-w-7xl items-center justify-between rounded-2xl border border-slate-200 bg-white px-4 py-3.5 shadow-sm sm:px-5"
      >
        <NavLink to="/" aria-label="Soil Grain AI home" className="group flex items-center gap-3 rounded-xl focus:outline-none focus:ring-2 focus:ring-green-200 focus:ring-offset-2 focus:ring-offset-white" onClick={closeMenu}>
          <span className="grid size-14 place-items-center rounded-2xl bg-white p-1.5 shadow-sm ring-1 ring-slate-200 transition-transform duration-200 group-hover:scale-105">
            <span className="relative grid size-full place-items-center rounded-xl bg-gradient-to-br from-green-400 via-green-600 to-green-800 text-white shadow-inner">
              <FaFlask className="size-5" aria-hidden="true" />
              <FaLeaf className="absolute -right-1 -top-1 size-3.5 text-green-100" aria-hidden="true" />
            </span>
          </span>
          <span className="leading-tight">
            <span className="block text-lg font-bold tracking-tight text-slate-900">Soil Grain</span>
            <span className="block text-xs font-semibold tracking-[0.18em] text-green-600">AI</span>
          </span>
        </NavLink>

        <div className="hidden items-center gap-1 md:flex">
          {navigation.map((item) => (
            <NavLink key={item.to} to={item.to} className={navLinkClass}>
              {({ isActive }) => (
                <>
                  {item.label}
                  {isActive && (
                    <motion.span
                      layoutId="active-nav-link"
                      className="absolute inset-x-3 -bottom-0.5 h-0.5 rounded-full bg-green-600"
                      transition={{ type: 'spring', stiffness: 380, damping: 30 }}
                    />
                  )}
                </>
              )}
            </NavLink>
          ))}
        </div>

        <NavLink
          to="/predict"
          className="primary-action hidden md:inline-flex"
        >
          Try the model <HiArrowUpRight aria-hidden="true" />
        </NavLink>

        <button
          type="button"
          className="icon-action grid size-10 text-slate-200 md:hidden"
          aria-label={isMenuOpen ? 'Close navigation menu' : 'Open navigation menu'}
          aria-expanded={isMenuOpen}
          onClick={() => setIsMenuOpen((open) => !open)}
        >
          {isMenuOpen ? <HiXMark className="size-5" /> : <HiBars3 className="size-5" />}
        </button>

        <AnimatePresence>
          {isMenuOpen && (
            <motion.div
              initial={{ opacity: 0, y: -8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -8 }}
              transition={{ duration: 0.18 }}
              className="absolute inset-x-4 top-[calc(100%+0.5rem)] rounded-2xl border border-slate-200 bg-white p-3 shadow-md sm:inset-x-6 md:hidden"
            >
              <div className="grid gap-1">
                {navigation.map((item) => (
                  <NavLink key={item.to} to={item.to} className={navLinkClass} onClick={closeMenu}>
                    {item.label}
                  </NavLink>
                ))}
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </nav>
    </header>
  );
}

export default Navbar;
