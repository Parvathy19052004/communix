/* ===================================================
   Communix — main.js
   jQuery + vanilla JS: form validation, UI effects
=================================================== */

$(function () {

  /* ── PASSWORD VISIBILITY TOGGLE ─────────────────── */
  $('.toggle-pw').on('click', function () {
    const $input = $(this).closest('.input-group').find('input');
    const isText  = $input.attr('type') === 'text';
    $input.attr('type', isText ? 'password' : 'text');
    $(this).find('i').toggleClass('bi-eye bi-eye-slash');
  });

  /* ── PASSWORD STRENGTH METER (register page) ────── */
  $('#reg-password').on('input', function () {
    const val   = $(this).val();
    const bar   = $('#pw-strength-bar');
    const label = $('#pw-strength-label');
    let score   = 0;
    if (val.length >= 8)                    score++;
    if (/[A-Z]/.test(val))                  score++;
    if (/[0-9]/.test(val))                  score++;
    if (/[^A-Za-z0-9]/.test(val))           score++;

    const levels = [
      { pct: 0,   cls: '',       text: 'Enter a password' },
      { pct: 25,  cls: 'weak',   text: 'Weak' },
      { pct: 50,  cls: 'medium', text: 'Fair' },
      { pct: 75,  cls: 'medium', text: 'Good' },
      { pct: 100, cls: 'strong', text: 'Strong' },
    ];
    const lvl = val.length === 0 ? levels[0] : levels[score];
    bar.css('width', lvl.pct + '%')
       .removeClass('weak medium strong')
       .addClass(lvl.cls);
    label.text(lvl.text);
  });

  /* ── REGISTER FORM VALIDATION ───────────────────── */
  $('#register-form').on('submit', function (e) {
    let valid = true;
    const username = $('#reg-username').val().trim();
    const email    = $('#reg-email').val().trim();
    const password = $('#reg-password').val();
    const confirm  = $('#reg-confirm').val();

    // Username
    if (username.length < 3) {
      showError('#reg-username', '#username-err', 'Username must be at least 3 characters.');
      valid = false;
    } else { clearError('#reg-username'); }

    // Email format
    const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRe.test(email)) {
      showError('#reg-email', null, null);
      valid = false;
    } else { clearError('#reg-email'); }

    // Password length
    if (password.length < 8) {
      showError('#reg-password', null, null);
      valid = false;
    } else { clearError('#reg-password'); }

    // Confirm password
    if (password !== confirm) {
      showError('#reg-confirm', '#confirm-err', 'Passwords do not match.');
      valid = false;
    } else { clearError('#reg-confirm'); }

    if (!valid) e.preventDefault();
  });

  /* ── LOGIN FORM VALIDATION ───────────────────────── */
  $('#login-form').on('submit', function (e) {
    let valid = true;
    if (!$('#login-username').val().trim()) {
      showError('#login-username', null, null);
      valid = false;
    } else { clearError('#login-username'); }

    if (!$('#login-password').val()) {
      showError('#login-password', null, null);
      valid = false;
    } else { clearError('#login-password'); }

    if (!valid) e.preventDefault();
  });

  /* ── SUBMIT (NEW POST) FORM VALIDATION ───────────── */
  $('#submit-form').on('submit', function (e) {
    let valid = true;
    if (!$('#community-select').val()) {
      showError('#community-select', null, null);
      valid = false;
    } else { clearError('#community-select'); }

    if (!$('#post-title').val().trim()) {
      showError('#post-title', null, null);
      valid = false;
    } else { clearError('#post-title'); }

    if (!valid) e.preventDefault();
  });

  /* ── POST TITLE CHARACTER COUNT ─────────────────── */
  $('#post-title').on('input', function () {
    $('#title-count').text($(this).val().length);
  });

  /* ── COMMENT FORM VALIDATION ────────────────────── */
  $('#comment-form').on('submit', function (e) {
    const body = $('#comment-body').val().trim();
    if (!body) {
      showError('#comment-body', null, null);
      e.preventDefault();
    } else { clearError('#comment-body'); }
  });

  /* ── HELPERS ─────────────────────────────────────── */
  function showError(inputSel, errSel, customMsg) {
    const $input = $(inputSel);
    $input.addClass('is-invalid');
    if (errSel && customMsg) $(errSel).text(customMsg);
    $input.one('input change', function () { clearError(inputSel); });
  }

  function clearError(inputSel) {
    $(inputSel).removeClass('is-invalid');
  }

  /* ── FLASH AUTO-DISMISS (4 s) ────────────────────── */
  setTimeout(() => {
    $('.alert.alert-success, .alert.alert-info').fadeOut(400, function () {
      $(this).remove();
    });
  }, 4000);

  /* ── VOTE BUTTON INSTANT FEEDBACK ───────────────── */
  $('.vote-btn').on('click', function (e) {
    $(this).css('transform', 'scale(1.4)');
    setTimeout(() => $(this).css('transform', ''), 200);
  });

});
