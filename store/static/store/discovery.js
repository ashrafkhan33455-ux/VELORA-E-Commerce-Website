const prefs = document.querySelector('#prefs');
const discover = document.querySelector('.discovery');
prefs.addEventListener('change', () => {
  const params = new URLSearchParams(location.search);
  if (discover) {
    for (const [key, value] of new FormData(discover)) params.set(key, value);
  }
  for (const [key, value] of new FormData(prefs)) params.set(key, value);
  location.assign('?' + params + location.hash);
});
if (discover) {
  for (const select of discover.querySelectorAll('select')) {
    select.addEventListener('change', () => discover.requestSubmit());
  }
}
const qty = document.querySelector('#qty');
if (qty) {
  document.querySelector('#up').onclick = () => qty.stepUp();
  document.querySelector('#down').onclick = () => qty.stepDown();
}
window.addEventListener('pageshow', e => { if (e.persisted) location.reload(); });
