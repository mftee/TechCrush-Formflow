const form = document.getElementById('contact-form');
const alertBox = document.getElementById('alert-box');
const rows = document.getElementById('rows');
const versionEl = document.getElementById('version');

function showAlert(text, type) {
  alertBox.innerHTML = '<div class="alert alert-' + type + '">' + text + '</div>';
}

async function loadRows() {
  try {
    const res = await fetch('/api/submissions');
    const data = await res.json();
    rows.innerHTML = '';
    data.forEach(function (item) {
      const tr = document.createElement('tr');
      [item.name, item.email, item.message].forEach(function (value) {
        const td = document.createElement('td');
        td.textContent = value;
        tr.appendChild(td);
      });
      rows.appendChild(tr);
    });
  } catch (err) {
    showAlert('Could not load submissions.', 'warning');
  }
}

async function loadVersion() {
  try {
    const res = await fetch('/api/version');
    const data = await res.json();
    versionEl.textContent = data.version;
  } catch (err) {
    versionEl.textContent = 'unavailable';
  }
}

form.addEventListener('submit', async function (event) {
  event.preventDefault();
  const payload = {
    name: document.getElementById('name').value,
    email: document.getElementById('email').value,
    message: document.getElementById('message').value,
  };
  try {
    const res = await fetch('/api/submissions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    if (res.ok) {
      showAlert('Saved. Thank you!', 'success');
      form.reset();
      loadRows();
    } else {
      showAlert('Something went wrong. Please try again.', 'danger');
    }
  } catch (err) {
    showAlert('Cannot reach the server.', 'danger');
  }
});

loadRows();
loadVersion();