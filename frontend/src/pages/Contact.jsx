import { useState } from 'react';
import { motion } from 'framer-motion';
import { HiAcademicCap, HiCheckCircle, HiEnvelope, HiMapPin, HiPhone, HiUserGroup } from 'react-icons/hi2';

const reveal = { hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0 } };
const initialValues = { name: '', email: '', subject: '', message: '' };

const contactDetails = [
  [HiUserGroup, 'Student researcher', 'Student name placeholder'],
  [HiAcademicCap, 'Supervisor', 'Supervisor name placeholder'],
  [HiAcademicCap, 'Institution', 'University or institution placeholder'],
  [HiEnvelope, 'Email', 'project.email@example.edu'],
  [HiPhone, 'Phone', '+00 000 000 0000'],
  [HiMapPin, 'Project location', 'Project location placeholder'],
];

const faqs = [
  ['What is Soil Grain AI?', 'Soil Grain AI is an image-based machine-learning project for exploring predicted cumulative grain-size distributions from soil surface photographs.'],
  ['How does a prediction work?', 'Upload one clear soil image. The system sends it through the trained prediction pipeline and returns predicted passing percentages for the reported sieve sizes.'],
  ['Which image formats are supported?', 'The prediction workspace accepts JPEG, PNG, and WebP images up to 10 MB. Clear, well-lit overhead photographs provide the best starting point.'],
  ['Can this replace laboratory testing?', 'No. Soil Grain AI is intended as a decision-support and exploratory tool. Use validated laboratory methods and engineering judgement where formal classification is required.'],
  ['How do I use the system?', 'Open the Prediction workspace, select a supported soil image, run the prediction, then review the resulting table and grain-size distribution chart.'],
];

function validate(values) {
  const errors = {};
  if (!values.name.trim()) errors.name = 'Enter your name.';
  if (!values.email.trim()) errors.email = 'Enter your email address.';
  else if (!/^\S+@\S+\.\S+$/.test(values.email)) errors.email = 'Enter a valid email address.';
  if (!values.subject.trim()) errors.subject = 'Enter a subject.';
  if (!values.message.trim()) errors.message = 'Enter a message.';
  return errors;
}

/** Client-side project contact page. */
function Contact() {
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState({});
  const [isSubmitted, setIsSubmitted] = useState(false);

  const updateField = (event) => {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    setIsSubmitted(false);
    if (errors[name]) setErrors((current) => ({ ...current, [name]: undefined }));
  };

  const submitForm = (event) => {
    event.preventDefault();
    const nextErrors = validate(values);
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length) return;
    setIsSubmitted(true);
    setValues(initialValues);
  };

  return (
    <div className="mx-auto max-w-7xl pb-4">
      <section className="relative isolate overflow-hidden rounded-3xl border border-white/10 bg-slate-900/60 px-6 py-14 shadow-2xl shadow-cyan-950/20 sm:px-10 sm:py-20 lg:px-16">
        <div className="absolute -right-24 -top-32 -z-10 size-96 rounded-full bg-cyan-400/10 blur-3xl" />
        <motion.div initial="hidden" animate="visible" variants={{ visible: { transition: { staggerChildren: 0.09 } } }} className="max-w-3xl">
          <motion.p variants={reveal} className="inline-flex items-center gap-2 rounded-full border border-cyan-300/20 bg-cyan-300/10 px-3 py-1.5 text-xs font-semibold tracking-[0.16em] text-cyan-200"><HiEnvelope className="size-4" aria-hidden="true" /> GET IN TOUCH</motion.p>
          <motion.h1 variants={reveal} className="mt-6 text-4xl font-bold tracking-tight text-white sm:text-5xl">Let’s talk about soil intelligence.</motion.h1>
          <motion.p variants={reveal} className="mt-6 max-w-2xl text-base leading-8 text-slate-300 sm:text-lg">Contact the Soil Grain AI project team for research, learning, or project-related enquiries. The form below provides client-side feedback only and does not send your information.</motion.p>
        </motion.div>
      </section>

      <section aria-labelledby="contact-heading" className="grid gap-8 py-16 sm:py-20 lg:grid-cols-[0.85fr_1.15fr]">
        <motion.aside initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal}>
          <p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">Project contact</p>
          <h2 id="contact-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">Project information</h2>
          <p className="mt-4 leading-7 text-slate-400">This academic project explores image-led soil grain-size prediction. Replace the details below with the relevant project contacts when they are available.</p>
          <dl className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-1">{contactDetails.map(([Icon, label, value]) => <div key={label} className="rounded-2xl border border-white/10 bg-white/[0.035] p-4"><dt className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-cyan-300"><Icon className="size-4" aria-hidden="true" /> {label}</dt><dd className="mt-2 break-words text-sm text-slate-300">{value}</dd></div>)}</dl>
        </motion.aside>

        <motion.section initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="rounded-3xl border border-white/10 bg-slate-900/50 p-6 sm:p-8" aria-labelledby="form-heading">
          <h2 id="form-heading" className="text-2xl font-bold tracking-tight text-white">Send a message</h2>
          <p className="mt-2 text-sm leading-6 text-slate-400">All fields are required. This demonstration form validates your entries locally only.</p>
          {isSubmitted && <motion.div role="status" initial={{ opacity: 0, y: -6 }} animate={{ opacity: 1, y: 0 }} className="mt-5 flex gap-3 rounded-xl border border-cyan-300/20 bg-cyan-300/10 px-4 py-3 text-sm text-cyan-50"><HiCheckCircle className="mt-0.5 size-5 shrink-0 text-cyan-200" aria-hidden="true" />Your message is ready. This demo does not submit data to a server.</motion.div>}
          <form noValidate onSubmit={submitForm} className="mt-6 grid gap-5">
            <div className="grid gap-5 sm:grid-cols-2">
              <Field label="Name" name="name" value={values.name} error={errors.name} onChange={updateField} autoComplete="name" />
              <Field label="Email" name="email" type="email" value={values.email} error={errors.email} onChange={updateField} autoComplete="email" />
            </div>
            <Field label="Subject" name="subject" value={values.subject} error={errors.subject} onChange={updateField} />
            <Field label="Message" name="message" value={values.message} error={errors.message} onChange={updateField} multiline />
            <button type="submit" className="inline-flex w-fit items-center justify-center rounded-xl bg-cyan-300 px-5 py-3 text-sm font-bold text-slate-950 transition hover:bg-cyan-200 focus:outline-none focus:ring-2 focus:ring-cyan-200 focus:ring-offset-2 focus:ring-offset-slate-900">Validate message</button>
          </form>
        </motion.section>
      </section>

      <section aria-labelledby="faq-heading" className="rounded-3xl border border-white/10 bg-slate-900/50 p-6 sm:p-10 lg:p-12">
        <motion.div initial="hidden" whileInView="visible" viewport={{ once: true, amount: 0.2 }} variants={reveal} className="max-w-2xl"><p className="text-sm font-semibold uppercase tracking-[0.18em] text-cyan-300">Frequently asked questions</p><h2 id="faq-heading" className="mt-3 text-3xl font-bold tracking-tight text-white sm:text-4xl">Helpful context before you begin.</h2></motion.div>
        <div className="mt-8 divide-y divide-white/10 rounded-2xl border border-white/10 bg-slate-950/40">{faqs.map(([question, answer], index) => <motion.details key={question} initial="hidden" whileInView="visible" viewport={{ once: true }} variants={reveal} transition={{ delay: index * 0.05 }} className="group p-5"><summary className="cursor-pointer list-none pr-8 text-base font-semibold text-white marker:hidden focus:outline-none focus:ring-2 focus:ring-cyan-200 focus:ring-offset-4 focus:ring-offset-slate-950">{question}<span className="float-right text-xl leading-5 text-cyan-300 transition group-open:rotate-45" aria-hidden="true">+</span></summary><p className="mt-3 max-w-3xl text-sm leading-6 text-slate-400">{answer}</p></motion.details>)}</div>
      </section>
    </div>
  );
}

function Field({ label, name, type = 'text', value, error, onChange, multiline = false, autoComplete }) {
  const inputId = `contact-${name}`;
  const describedBy = error ? `${inputId}-error` : undefined;
  const className = `mt-2 w-full rounded-xl border bg-slate-950/50 px-4 py-3 text-sm text-white outline-none transition placeholder:text-slate-600 focus:ring-2 focus:ring-cyan-200 focus:ring-offset-2 focus:ring-offset-slate-900 ${error ? 'border-rose-300/60 focus:ring-rose-200' : 'border-white/15 focus:border-cyan-300/50'}`;
  return <div><label htmlFor={inputId} className="text-sm font-semibold text-slate-200">{label}</label>{multiline ? <textarea id={inputId} name={name} value={value} onChange={onChange} aria-invalid={Boolean(error)} aria-describedby={describedBy} className={`${className} min-h-32 resize-y`} /> : <input id={inputId} name={name} type={type} value={value} onChange={onChange} autoComplete={autoComplete} aria-invalid={Boolean(error)} aria-describedby={describedBy} className={className} />}{error && <p id={describedBy} role="alert" className="mt-2 text-sm text-rose-200">{error}</p>}</div>;
}

export default Contact;
