import { motion } from 'framer-motion';
import { HiArrowLeft, HiExclamationTriangle } from 'react-icons/hi2';
import { Link } from 'react-router-dom';

/** Fallback page for unrecognized routes. */
function NotFound() {
  return <motion.section initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="mx-auto grid min-h-[52vh] max-w-2xl place-items-center py-10 text-center">
    <div className="rounded-3xl border border-white/10 bg-slate-900/60 p-8 shadow-xl shadow-cyan-950/10 sm:p-12">
      <span className="mx-auto grid size-14 place-items-center rounded-2xl bg-cyan-300/10 text-cyan-200"><HiExclamationTriangle className="size-7" aria-hidden="true" /></span>
      <p className="mt-6 text-sm font-semibold tracking-[0.18em] text-cyan-300">ERROR 404</p>
      <h1 className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">Page not found</h1>
      <p className="mt-4 leading-7 text-slate-400">The page you requested is not available or may have moved.</p>
      <Link to="/" className="mt-8 inline-flex items-center gap-2 rounded-xl bg-cyan-300 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-cyan-200 focus:outline-none focus:ring-2 focus:ring-cyan-200 focus:ring-offset-2 focus:ring-offset-slate-900"><HiArrowLeft className="size-4" aria-hidden="true" /> Return home</Link>
    </div>
  </motion.section>;
}

export default NotFound;
