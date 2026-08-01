import { HiArrowUpRight, HiBeaker } from 'react-icons/hi2';
import { FaGithub, FaLinkedinIn, FaXTwitter } from 'react-icons/fa6';
import { Link } from 'react-router-dom';

const quickLinks = [
  { label: 'Home', to: '/' },
  { label: 'Prediction', to: '/predict' },
  { label: 'History', to: '/history' },
  { label: 'About', to: '/about' },
  { label: 'Contact', to: '/contact' },
];

const technologies = ['React', 'Tailwind CSS', 'TensorFlow', 'Python'];

/** Shared informational footer. */
function Footer() {
  return (
    <footer className="mt-8 border-t border-white/10 bg-[#06101d]/80 px-4 py-12 backdrop-blur-sm sm:px-6 lg:px-8">
      <div className="mx-auto grid max-w-7xl gap-10 md:grid-cols-2 lg:grid-cols-[1.4fr_0.8fr_1fr]">
        <section>
          <div className="flex items-center gap-3">
            <span className="grid size-10 place-items-center rounded-xl bg-gradient-to-br from-teal-200 to-cyan-400 text-slate-950 shadow-lg shadow-cyan-950/30">
              <HiBeaker className="size-5" aria-hidden="true" />
            </span>
            <span className="font-bold text-white">Soil Grain AI</span>
          </div>
          <p className="mt-4 max-w-sm text-sm leading-6 text-slate-400">
            Intelligent soil grain-size distribution analysis from surface imagery, built for modern geotechnical workflows.
          </p>
          <div className="mt-5 flex gap-2" aria-label="Social links are not configured">
            {[FaGithub, FaLinkedinIn, FaXTwitter].map((Icon, index) => (
              <button
                type="button"
                key={index}
                disabled
                aria-label="Social link unavailable"
                title="Social link unavailable"
                className="grid size-9 cursor-not-allowed place-items-center rounded-lg border border-white/10 text-slate-600"
              >
                <Icon className="size-4" aria-hidden="true" />
              </button>
            ))}
          </div>
        </section>

        <section>
          <h2 className="text-sm font-semibold text-white">Explore</h2>
          <ul className="mt-4 space-y-3">
            {quickLinks.map((link) => (
              <li key={link.to}>
                <Link to={link.to} className="inline-flex items-center gap-1 rounded text-sm text-slate-400 transition hover:text-cyan-200 focus:outline-none focus:ring-2 focus:ring-cyan-200 focus:ring-offset-2 focus:ring-offset-slate-950">
                  {link.label} <HiArrowUpRight className="size-3.5" aria-hidden="true" />
                </Link>
              </li>
            ))}
          </ul>
        </section>

        <section>
          <h2 className="text-sm font-semibold text-white">Built with</h2>
          <div className="mt-4 flex flex-wrap gap-2">
            {technologies.map((technology) => (
              <span key={technology} className="rounded-full border border-white/10 bg-white/5 px-3 py-1.5 text-xs font-medium text-slate-300">
                {technology}
              </span>
            ))}
          </div>
        </section>
      </div>
      <div className="mx-auto mt-10 flex max-w-7xl flex-col gap-2 border-t border-white/10 pt-6 text-xs text-slate-500 sm:flex-row sm:items-center sm:justify-between">
        <p>© {new Date().getFullYear()} Soil Grain AI. All rights reserved.</p>
        <p>AI-powered soil analysis platform</p>
      </div>
    </footer>
  );
}

export default Footer;
