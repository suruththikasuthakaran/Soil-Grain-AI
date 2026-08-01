import { motion } from 'framer-motion';
import {
  HiArrowRight,
  HiChartBarSquare,
  HiCheckCircle,
  HiCpuChip,
  HiPhoto,
  HiSparkles,
} from 'react-icons/hi2';
import { Link } from 'react-router-dom';

const features = [
  {
    icon: HiPhoto,
    title: 'Image-led analysis',
    description: 'Turn surface photographs into a structured view of soil particle-size distribution.',
  },
  {
    icon: HiChartBarSquare,
    title: 'Clear grain profiles',
    description: 'Explore cumulative grain-size predictions in a format designed for practical interpretation.',
  },
  {
    icon: HiCheckCircle,
    title: 'Consistent workflow',
    description: 'Use one focused prediction flow from image selection through to an interpretable result.',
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
      <section className="glass-panel relative isolate overflow-hidden rounded-3xl px-6 py-16 sm:px-10 sm:py-20 lg:px-16 lg:py-24">
        <div className="absolute -right-32 -top-32 -z-10 size-96 rounded-full bg-cyan-400/10 blur-3xl" />
        <div className="absolute -bottom-44 left-1/3 -z-10 size-96 rounded-full bg-blue-600/10 blur-3xl" />
        <motion.div
          initial="hidden"
          animate="visible"
          variants={{ visible: { transition: { staggerChildren: 0.1 } } }}
          className="max-w-3xl"
        >
          <motion.p variants={reveal} className="inline-flex items-center gap-2 rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1.5 text-xs font-semibold tracking-[0.16em] text-cyan-200">
            <HiSparkles className="size-4" aria-hidden="true" />
            IMAGE-BASED SOIL INTELLIGENCE
          </motion.p>
          <motion.h1 variants={reveal} className="mt-6 text-4xl font-bold tracking-tight text-white sm:text-5xl lg:text-6xl">
            See the grain-size story in every soil image.
          </motion.h1>
          <motion.p variants={reveal} className="mt-6 max-w-2xl text-base leading-8 text-slate-300 sm:text-lg">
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
      </section>

      <section aria-labelledby="features-heading" className="py-16 sm:py-20">
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="max-w-2xl">
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">Purpose-built insight</p>
          <h2 id="features-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">A focused path from image to insight.</h2>
          <p className="mt-4 leading-7 text-slate-400">The interface is designed around the essential steps of visual soil assessment, with a clear route into the prediction experience.</p>
        </motion.div>
        <div className="mt-10 grid gap-5 md:grid-cols-3">
          {features.map(({ icon: Icon, title, description }, index) => (
            <motion.article
              key={title}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true, amount: 0.2 }}
              variants={reveal}
              transition={{ delay: index * 0.08 }}
              className="surface-card rounded-2xl p-6 transition hover:-translate-y-1 hover:border-cyan-300/30 hover:bg-cyan-300/[0.045]"
            >
              <span className="grid size-11 place-items-center rounded-xl bg-cyan-300/10 text-cyan-200">
                <Icon className="size-5" aria-hidden="true" />
              </span>
              <h3 className="mt-5 text-lg font-semibold text-white">{title}</h3>
              <p className="mt-2 text-sm leading-6 text-slate-400">{description}</p>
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
