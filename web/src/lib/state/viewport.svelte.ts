/** True below 900 px. Charts use it to pick a narrower viewBox so 11 px text stays 11 px on a phone. */
export const vp = $state({ phone: false });
if (typeof matchMedia !== 'undefined') {
  const mq = matchMedia('(max-width: 899px)');
  vp.phone = mq.matches;
  mq.addEventListener('change', (e) => (vp.phone = e.matches));
}
