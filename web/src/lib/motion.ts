/** Scroll-reveal action: adds class "in" once the element is 15% visible. Optional stagger delay in ms. */
export function reveal(node: HTMLElement, delay = 0) {
  node.classList.add('rv');
  node.style.setProperty('--d', `${delay}ms`);
  if (typeof IntersectionObserver === 'undefined') { node.classList.add('in'); return {}; }
  const io = new IntersectionObserver((es) => {
    for (const e of es) if (e.isIntersecting) { node.classList.add('in'); io.disconnect(); }
  }, { threshold: 0.15, rootMargin: '0px 0px -40px 0px' });
  io.observe(node);
  return { destroy: () => io.disconnect() };
}

/** Calls cb(true) the first time the element is visible. Used to start count-ups and chart draws. */
export function onSeen(node: Element, cb: () => void, threshold = 0.25) {
  if (typeof IntersectionObserver === 'undefined') { cb(); return () => {}; }
  const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { cb(); io.disconnect(); } }, { threshold });
  io.observe(node);
  return () => io.disconnect();
}

/** Material "emphasized decelerate" as a JS easing for Tween. */
export const emphasized = (t: number) => 1 - Math.pow(1 - t, 4);
