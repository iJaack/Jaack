document.getElementById('site-menu')?.addEventListener('click', function (e) {
  var a = e.target.closest('a[href]');
  if (a && typeof this.hidePopover === 'function' && this.matches(':popover-open')) this.hidePopover();
});
