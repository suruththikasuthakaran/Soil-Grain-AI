import { motion } from 'framer-motion';
import {
  HiArrowPath,
  HiChartBarSquare,
  HiCheckCircle,
  HiCircleStack,
  HiCloudArrowUp,
  HiCpuChip,
  HiCubeTransparent,
  HiLightBulb,
  HiPhoto,
  HiSquares2X2,
} from 'react-icons/hi2';

const reveal = { hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0 } };

const objectives = [
  ['Faster assessment', 'Turn a representative surface photograph into a readable grain-size profile in one focused workflow.'],
  ['Consistent insight', 'Apply the same preprocessing and prediction approach across images to support repeatable exploration.'],
  ['Clear interpretation', 'Present cumulative percentages in a practical format that complements geotechnical judgement.'],
];

const workflow = [
  [HiCloudArrowUp, 'Upload a soil image', 'A clear, well-lit surface photograph is selected in the prediction workspace.'],
  [HiPhoto, 'Prepare the image', 'The image follows the shared preprocessing path used during model development.'],
  [HiCpuChip, 'Run predictive models', 'Trained regression models estimate cumulative grain-size percentages.'],
  [HiChartBarSquare, 'Review the distribution', 'The result is returned as a table and cumulative grain-size curve for interpretation.'],
];

const models = [
  ['Custom CNN', 'A convolutional neural network designed to learn grain-texture features directly from soil imagery.'],
  ['EfficientNetB0', 'A transfer-learning vision model that provides efficient, high-capacity image representations.'],
  ['Random Forest Regressor', 'A tree-based regression baseline for modelling engineered visual features.'],
  ['KNN Regressor', 'A neighbourhood-based baseline that compares samples with similar feature profiles.'],
];

const technologies = ['React', 'Vite', 'Tailwind CSS', 'Framer Motion', 'Axios', 'Python', 'TensorFlow / Keras', 'scikit-learn'];

/** Project overview for the Soil Grain AI workflow and technology. */
function About() {
  return (
    <div className="mx-auto max-w-7xl pb-4">
      <section className="relative isolate overflow-hidden rounded-3xl border border-white/10 bg-slate-900/60 px-6 py-14 shadow-2xl shadow-cyan-950/20 sm:px-10 sm:py-20 lg:px-16">
        <div className="absolute -right-24 -top-32 -z-10 size-96 rounded-full bg-cyan-400/10 blur-3xl" />
        <div className="absolute -bottom-48 left-1/4 -z-10 size-96 rounded-full bg-blue-600/10 blur-3xl" />
        <motion.div initial="hidden" animate="visible" variants={{ visible: { transition: { staggerChildren: 0.09 } } }} className="max-w-3xl">
          <motion.p variants={reveal} className="inline-flex items-center gap-2 rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1.5 text-xs font-semibold tracking-[0.16em] text-cyan-200"><HiLightBulb className="size-4" aria-hidden="true" /> ABOUT SOIL GRAIN AI</motion.p>
          <motion.h1 variants={reveal} className="mt-6 text-4xl font-bold tracking-tight text-white sm:text-5xl">Practical soil insight, informed by imagery.</motion.h1>
          <motion.p variants={reveal} className="mt-6 max-w-2xl text-base leading-8 text-slate-300 sm:text-lg">Soil Grain AI is an image-based machine-learning project that explores cumulative grain-size distributions from soil surface photographs. It brings computer vision, regression, and a focused interpretation workspace together for modern geotechnical workflows.</motion.p>
        </motion.div>
      </section>

      <section aria-labelledby="challenge-heading" className="grid gap-6 py-16 sm:py-20 lg:grid-cols-2">
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal}>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">The challenge</p>
          <h2 id="challenge-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">Grain-size insight is valuable, but conventional assessment can be slow.</h2>
          <p className="mt-5 leading-7 text-slate-400">Particle-size distribution is central to understanding soil behaviour. Laboratory testing remains essential, yet early-stage review often benefits from a fast, consistent visual perspective. Soil Grain AI investigates whether soil imagery can help make that first review more accessible and structured.</p>
        </motion.div>
        <motion.aside initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="rounded-3xl border border-cyan-300/20 bg-gradient-to-br from-cyan-300/15 to-blue-600/10 p-7 sm:p-8">
          <HiCheckCircle className="size-9 text-cyan-200" aria-hidden="true" />
          <p className="mt-5 text-xl font-semibold leading-8 text-white">A decision-support view, designed to complement—not replace—laboratory testing and engineering judgement.</p>
        </motion.aside>
      </section>

      <section aria-labelledby="objectives-heading" className="rounded-3xl border border-white/10 bg-slate-900/50 p-6 sm:p-10 lg:p-12">
        <div className="max-w-2xl"><p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">Project objectives</p><h2 id="objectives-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">Built for focused, explainable exploration.</h2></div>
        <div className="mt-10 grid gap-5 md:grid-cols-3">{objectives.map(([title, description], index) => <motion.article key={title} initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} transition={{ delay: index * 0.08 }} className="rounded-2xl border border-white/10 bg-slate-950/40 p-6"><span className="text-sm font-bold tracking-[0.18em] text-cyan-300">0{index + 1}</span><h3 className="mt-4 text-lg font-semibold text-white">{title}</h3><p className="mt-2 text-sm leading-6 text-slate-400">{description}</p></motion.article>)}</div>
      </section>

      <section aria-labelledby="workflow-heading" className="py-16 sm:py-20">
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="max-w-2xl"><p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">End-to-end workflow</p><h2 id="workflow-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">From soil image to grain-size prediction.</h2><p className="mt-4 leading-7 text-slate-400">Each stage supports a concise path from a photograph to an interpretable predicted distribution.</p></motion.div>
        <ol className="mt-10 grid gap-5 md:grid-cols-2 xl:grid-cols-4">{workflow.map(([Icon, title, description], index) => <motion.li key={title} initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} transition={{ delay: index * 0.08 }} className="relative rounded-2xl border border-white/10 bg-white/[0.035] p-6 transition hover:-translate-y-1 hover:border-cyan-300/30"><span className="grid size-11 place-items-center rounded-xl bg-cyan-300/10 text-cyan-200"><Icon className="size-5" aria-hidden="true" /></span><span className="absolute right-6 top-6 text-xs font-bold tracking-[0.16em] text-cyan-300">0{index + 1}</span><h3 className="mt-5 text-lg font-semibold text-white">{title}</h3><p className="mt-2 text-sm leading-6 text-slate-400">{description}</p></motion.li>)}</ol>
      </section>

      <section aria-labelledby="models-heading" className="grid gap-8 lg:grid-cols-[0.9fr_1.1fr] lg:items-start">
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="rounded-3xl border border-white/10 bg-slate-900/50 p-7 sm:p-8"><HiCpuChip className="size-9 text-cyan-200" aria-hidden="true" /><p className="mt-6 text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">AI and machine learning</p><h2 id="models-heading" className="mt-3 text-3xl font-bold tracking-tight text-white">Comparing complementary regression approaches.</h2><p className="mt-5 leading-7 text-slate-400">The project evaluates deep-learning image models alongside conventional machine-learning regressors, helping compare feature-learning and feature-based modelling strategies.</p></motion.div>
        <div className="grid gap-4 sm:grid-cols-2">{models.map(([name, description], index) => <motion.article key={name} initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} transition={{ delay: index * 0.07 }} className="rounded-2xl border border-white/10 bg-slate-950/40 p-6"><h3 className="text-lg font-semibold text-cyan-100">{name}</h3><p className="mt-3 text-sm leading-6 text-slate-400">{description}</p></motion.article>)}</div>
      </section>

      <section aria-labelledby="architecture-heading" className="py-16 sm:py-20">
        <div className="rounded-3xl border border-white/10 bg-slate-900/50 p-6 sm:p-10 lg:p-12"><p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">System architecture</p><h2 id="architecture-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">A connected pipeline, from pixels to predicted percentages.</h2><div className="mt-10 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">{[[HiPhoto, 'Image input'], [HiArrowPath, 'Preprocessing'], [HiCubeTransparent, 'Model inference'], [HiChartBarSquare, 'Distribution output']].map(([Icon, label], index) => <motion.div key={label} initial="hidden" whileInView="visible" viewport={{ once: true }} variants={reveal} transition={{ delay: index * 0.08 }} className="relative rounded-2xl border border-white/10 bg-slate-950/40 p-5"><Icon className="size-6 text-cyan-200" aria-hidden="true" /><p className="mt-4 font-semibold text-white">{label}</p>{index < 3 && <span className="absolute -right-3 top-1/2 hidden size-6 rotate-45 border-r border-t border-cyan-300/40 lg:block" aria-hidden="true" />}</motion.div>)}</div><p className="mt-6 text-sm leading-6 text-slate-400">The frontend submits an image to the prediction API; the backend applies its trained pipeline and returns cumulative grain-size values for the responsive results interface.</p></div>
      </section>

      <section aria-labelledby="stack-heading" className="grid gap-6 lg:grid-cols-2"><motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="rounded-3xl border border-white/10 bg-white/[0.035] p-7"><HiSquares2X2 className="size-8 text-cyan-200" aria-hidden="true" /><h2 id="stack-heading" className="mt-5 text-2xl font-bold text-white">Technology stack</h2><div className="mt-5 flex flex-wrap gap-2">{technologies.map((technology) => <span key={technology} className="rounded-full border border-cyan-100/15 bg-slate-950/40 px-3 py-1.5 text-xs font-medium text-cyan-100">{technology}</span>)}</div></motion.div><motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="rounded-3xl border border-white/10 bg-white/[0.035] p-7"><HiCircleStack className="size-8 text-cyan-200" aria-hidden="true" /><h2 className="mt-5 text-2xl font-bold text-white">Benefits and applications</h2><p className="mt-3 text-sm leading-6 text-slate-400">The project can support preliminary site investigation, academic research, construction-material screening, field documentation, and training workflows where a fast image-led perspective is useful.</p><p className="mt-3 text-sm leading-6 text-slate-400">Its expected benefit is a faster route to structured discussion—not a substitute for validated laboratory classification where that is required.</p></motion.div></section>
    </div>
  );
}

export default About;
