import { motion } from 'framer-motion';
import {
  HiArrowRight,
  HiChartBarSquare,
  HiCheckCircle,
  HiCpuChip,
  HiArrowDownTray,
  HiPhoto,
  HiSparkles,
} from 'react-icons/hi2';
import { FaLeaf } from 'react-icons/fa6';
import { Link } from 'react-router-dom';

const features = [
  {
    icon: HiPhoto,
    title: 'Image Based',
    description: 'Upload soil surface images.',
  },
  {
    icon: HiCpuChip,
    title: 'AI Models',
    description: 'CNN, EfficientNetB0, Random Forest, KNN',
  },
  {
    icon: HiChartBarSquare,
    title: 'Prediction',
    description: 'Predict cumulative grain-size distribution.',
  },
  {
    icon: HiArrowDownTray,
    title: 'Export',
    description: 'Download CSV and prediction reports.',
  },
];

const workflow = [
  ['01', 'Add soil images', 'Select representative surface images for the sample you want to assess.'],
  ['02', 'Run the model', 'Soil Grain AI prepares the image data and applies the trained prediction workflow.'],
  ['03', 'Review the profile', 'Read the resulting cumulative distribution and use it to support your analysis.'],
];

const reveal = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0 },
};

/** Responsive landing page introducing the Soil Grain AI prediction experience. */
function Home() {
  return (
    <div className="mx-auto max-w-7xl pb-4">
      <section className="relative isolate overflow-hidden rounded-3xl border border-slate-200 bg-white px-6 py-12 shadow-sm sm:px-10 sm:py-16 lg:grid lg:grid-cols-[1.05fr_.95fr] lg:gap-10 lg:px-14 lg:py-20">
        <motion.div
          initial="hidden"
          animate="visible"
          variants={{ visible: { transition: { staggerChildren: 0.1 } } }}
          className="relative z-10 flex max-w-3xl flex-col justify-center"
        >
          <motion.p variants={reveal} className="inline-flex w-fit items-center gap-2 rounded-full border border-green-200 bg-green-100 px-4 py-2 text-xs font-semibold tracking-[0.14em] text-green-800">
            <FaLeaf className="size-4" aria-hidden="true" />
            IMAGE-BASED SOIL INTELLIGENCE
          </motion.p>
          <motion.h1 variants={reveal} className="mt-6 text-4xl font-bold leading-[1.08] tracking-tight text-slate-900 sm:text-5xl lg:text-6xl">
            See the grain-size story in every soil image.
          </motion.h1>
          <motion.p variants={reveal} className="mt-6 max-w-xl text-base leading-8 text-slate-600 sm:text-lg">
            Soil Grain AI applies deep-learning workflows to surface imagery, helping geotechnical teams explore predicted cumulative grain-size distributions with greater speed and clarity.
          </motion.p>
          <motion.div variants={reveal} className="mt-9 flex flex-col gap-3 sm:flex-row">
            <Link to="/predict" className="primary-action">
              Start a prediction <HiArrowRight className="size-4" aria-hidden="true" />
            </Link>
            <a
              href="#workflow"
              className="secondary-action"
            >
              See how it works
            </a>
          </motion.div>
        </motion.div>
        {/* Replace this placeholder with a local soil photograph at frontend/src/assets/soil-hero.jpg when available. */}
        <motion.div initial={{ opacity: 0, scale: .98 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: .45 }} className="hero-image-placeholder relative mt-10 min-h-[320px] overflow-hidden rounded-3xl border border-green-100 shadow-[0_18px_50px_rgba(20,83,45,.14)] lg:mt-0 lg:min-h-[520px]" aria-label="Soil photograph placeholder">
          <div className="absolute inset-0 bg-gradient-to-br from-amber-200 via-stone-200 to-green-100" />
          <div className="absolute inset-0 opacity-90 [background-image:radial-gradient(ellipse_at_22%_78%,rgba(68,37,17,.72)_0_3%,transparent_3.5%),radial-gradient(ellipse_at_42%_60%,rgba(92,52,24,.68)_0_4%,transparent_4.5%),radial-gradient(ellipse_at_76%_82%,rgba(65,38,19,.75)_0_4%,transparent_4.5%),radial-gradient(ellipse_at_62%_32%,rgba(107,64,31,.50)_0_5%,transparent_5.5%)]" />
          <div className="absolute inset-0 bg-gradient-to-t from-stone-950/45 via-transparent to-white/10" />
          <div className="absolute inset-0 grid place-items-center"><span className="grid size-20 place-items-center rounded-full border border-white/70 bg-white/85 text-green-600 shadow-sm"><FaLeaf className="size-9" aria-hidden="true" /></span></div>
          <span className="absolute bottom-5 left-5 rounded-full border border-white/60 bg-white/85 px-3 py-1.5 text-xs font-semibold tracking-wide text-green-800">Soil image placeholder</span>
        </motion.div>
      </section>

      <section aria-label="Core features" className="relative z-20 -mt-2 px-0 sm:-mt-6 sm:px-6 lg:-mt-10">
        <div className="grid overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-md md:grid-cols-2 lg:grid-cols-4">
          {features.map(({ icon: Icon, title, description }, index) => (
            <motion.article
              key={title}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true, amount: 0.2 }}
              variants={reveal}
              transition={{ delay: index * 0.08 }}
              className="group border-b border-slate-200 p-6 transition-colors hover:bg-green-50/60 md:border-r lg:border-b-0"
            >
              <span className="grid size-12 place-items-center rounded-full bg-green-100 text-green-600">
                <Icon className="size-6" aria-hidden="true" />
              </span>
              <h3 className="mt-4 text-base font-semibold text-slate-900">{title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-600">{description}</p>
            </motion.article>
          ))}
        </div>
      </section>

      <section id="workflow" aria-labelledby="workflow-heading" className="glass-panel rounded-3xl p-6 sm:p-10 lg:p-12">
        <div className="flex flex-col gap-4 lg:flex-row lg:items-end lg:justify-between">
          <div className="max-w-2xl">
            <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">Prediction workflow</p>
            <h2 id="workflow-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">Simple inputs. Structured output.</h2>
          </div>
          <p className="max-w-md text-sm leading-6 text-slate-400">A concise workflow keeps the analysis focused on the information needed for informed soil assessment.</p>
        </div>
        <ol className="mt-10 grid gap-6 lg:grid-cols-3">
          {workflow.map(([number, title, description], index) => (
            <motion.li
              key={number}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true, amount: 0.25 }}
              variants={reveal}
              transition={{ delay: index * 0.1 }}
              className="relative rounded-2xl border border-white/10 bg-slate-950/40 p-6"
            >
              <span className="text-sm font-bold tracking-[0.18em] text-cyan-300">{number}</span>
              <h3 className="mt-4 text-lg font-semibold text-white">{title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-400">{description}</p>
            </motion.li>
          ))}
        </ol>
      </section>

      <section aria-labelledby="technology-heading" className="grid gap-8 py-16 sm:py-20 lg:grid-cols-[1.1fr_0.9fr] lg:items-center">
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal}>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">AI and deep learning</p>
          <h2 id="technology-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">Modern computer vision for geotechnical exploration.</h2>
          <p className="mt-5 max-w-2xl leading-7 text-slate-400">The project brings image preprocessing, deep-learning models, and particle-size prediction together in a single analysis experience tailored to soil imagery.</p>
        </motion.div>
        <motion.div
          initial="hidden"
          whileInView="visible"
          viewport={{ once: true, amount: 0.2 }}
          variants={reveal}
          className="rounded-3xl border border-cyan-300/20 bg-gradient-to-br from-cyan-300/15 to-blue-600/10 p-7 sm:p-8"
        >
          <HiCpuChip className="size-9 text-cyan-200" aria-hidden="true" />
          <p className="mt-6 text-xl font-semibold leading-8 text-white">Designed around intelligent visual analysis and readable grain-size outputs.</p>
          <div className="mt-6 flex flex-wrap gap-2">
            {['Computer vision', 'Deep learning', 'Image preprocessing', 'Grain-size regression'].map((technology) => (
              <span key={technology} className="rounded-full border border-cyan-100/15 bg-slate-950/30 px-3 py-1.5 text-xs font-medium text-cyan-100">{technology}</span>
            ))}
          </div>
        </motion.div>
      </section>

      <section className="border-t border-white/10 pt-4">
        <div className="rounded-3xl border border-cyan-200/20 bg-cyan-300 px-6 py-10 text-center shadow-sm sm:px-10 sm:py-12">
          <h2 className="text-3xl font-bold tracking-tight text-slate-950 sm:text-4xl">Ready to explore a soil sample?</h2>
          <p className="mx-auto mt-3 max-w-xl leading-7 text-slate-700">Move from surface imagery to a predicted grain-size profile in the Soil Grain AI workspace.</p>
          <Link to="/predict" className="mt-7 inline-flex items-center gap-2 rounded-xl bg-slate-950 px-5 py-3 text-sm font-bold text-white transition hover:-translate-y-0.5 hover:bg-slate-800 focus:outline-none focus:ring-2 focus:ring-slate-950 focus:ring-offset-2 focus:ring-offset-cyan-300">
            Open prediction workspace <HiArrowRight className="size-4" aria-hidden="true" />
          </Link>
        </div>
      </section>
    </div>
  );
}

export default Home;
