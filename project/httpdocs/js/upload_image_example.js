// Пример загрузки изображения через fetch
// Использование: подключите этот скрипт на странице с <input type="file" id="imageInput"> и кнопкой загрузки

async function uploadImage(file) {
  const formData = new FormData();
  formData.append('image', file);

  const resp = await fetch('/api/upload_image.php', {
    method: 'POST',
    body: formData,
    credentials: 'include'
  });

  if (!resp.ok) {
    const txt = await resp.text();
    throw new Error('Upload failed: ' + resp.status + ' ' + txt);
  }

  return resp.json();
}

// Пример простого обработчика
document.addEventListener('DOMContentLoaded', () => {
  const input = document.getElementById('imageInput');
  const btn = document.getElementById('uploadBtn');
  const preview = document.getElementById('uploadPreview');

  if (!input || !btn) return;

  btn.addEventListener('click', async () => {
    if (!input.files || input.files.length === 0) return alert('Choose file');
    const file = input.files[0];
    try {
      const result = await uploadImage(file);
      if (result && result.url) {
        alert('Uploaded: ' + result.url);
        if (preview) preview.src = result.url;
      }
    } catch (err) {
      alert(err.message);
    }
  });
});
