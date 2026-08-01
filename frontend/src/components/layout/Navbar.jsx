import { AnimatePresence, motion } from 'framer-motion';
import { useEffect, useState } from 'react';
import { HiArrowUpRight, HiBars3, HiBeaker, HiXMark } from 'react-icons/hi2';
import { NavLink } from 'react-router-dom';

const navigation = [
  { label: 'Home', to: '/' },
  { label: 'Prediction', to: '/predict' },
  { label: 'History', to: '/history' },
  { label: 'About', to: '/about' },
  { label: 'Contact', to: '/contact' },
];

const navLinkClass = ({ isActive }) =>
  `relative rounded-lg px-3 py-2 text-sm font-medium transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-cyan-200 focus:ring-offset-2 focus:ring-offset-slate-950 ${
    isActive ? 'text-cyan-200' : 'text-slate-300 hover:text-white'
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
        className="glass-panel mx-auto flex max-w-7xl items-center justify-between rounded-2xl px-4 py-3.5 backdrop-blur-xl sm:px-5"
      >
        <NavLink to="/" aria-label="Soil Grain AI home" className="group flex items-center gap-3 rounded-xl focus:outline-none focus:ring-2 focus:ring-cyan-200 focus:ring-offset-2 focus:ring-offset-slate-950" onClick={closeMenu}>
          <span className="grid size-10 place-items-center rounded-xl bg-gradient-to-br from-teal-200 to-cyan-400 text-slate-950 shadow-lg shadow-cyan-500/20 transition-transform duration-300 group-hover:scale-105">
            <HiBeaker className="size-5" aria-hidden="true" />
          </span>
          <span className="leading-tight">
            <span className="block text-sm font-bold tracking-wide text-white">Soil Grain</span>
            <span className="block text-xs font-medium tracking-[0.2em] text-cyan-300">AI</span>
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
                      className="absolute inset-x-3 -bottom-0.5 h-0.5 rounded-full bg-cyan-300"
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
              className="glass-panel absolute inset-x-4 top-[calc(100%+0.5rem)] rounded-2xl p-3 backdrop-blur-xl sm:inset-x-6 md:hidden"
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
