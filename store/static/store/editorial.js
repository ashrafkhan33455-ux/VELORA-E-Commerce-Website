(() => {
  const menu = document.querySelector('.account');
  document.addEventListener('click', e => {
    if (!menu.contains(e.target)) menu.open = false;
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary').focus();
    }
  });
  const controls = document.querySelector('.switch');
  if (!controls) return;
  const slides = document.querySelectorAll('.spread');
  let index = 0;
  controls.hidden = false;
  for (const button of controls.querySelectorAll('button')) {
    button.addEventListener('click', () => {
      slides[index].hidden = true;
      index = (index + Number(button.dataset.step) + slides.length) % slides.length;
      slides[index].hidden = false;
      controls.querySelector('span').textContent = String(index + 1).padStart(2, '0');
    });
  }
})();
