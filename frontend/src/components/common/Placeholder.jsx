/** Reusable temporary content marker for unfinished feature areas. */
function Placeholder({ title }) {
  return <section aria-label={title}>{title} placeholder</section>;
}

export default Placeholder;
