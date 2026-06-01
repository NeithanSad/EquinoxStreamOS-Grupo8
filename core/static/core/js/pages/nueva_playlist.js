function setCover(swatch, imageUrl) {
    document.querySelectorAll('.gp-swatch').forEach((item) => item.classList.remove('active'));
    swatch.classList.add('active');

    const preview = document.getElementById('coverPreview');
    if (preview) {
        preview.style.backgroundImage = `linear-gradient(180deg, rgba(0,0,0,.08), rgba(0,0,0,.42)), url('${imageUrl}')`;
    }
}

function initCoverPicker() {
    document.querySelectorAll('.gp-swatch[data-cover]').forEach((swatch) => {
        swatch.addEventListener('click', () => {
            const cover = swatch.getAttribute('data-cover');
            if (cover) {
                setCover(swatch, cover);
            }
        });
    });
}

function initPlaylistNamePreview() {
    const input = document.getElementById('nombrePlaylist');
    const previewText = document.querySelector('.playlist-preview-text');
    if (!input || !previewText) {
        return;
    }

    input.addEventListener('input', () => {
        previewText.textContent = input.value || 'Tu nueva playlist';
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initCoverPicker();
    initPlaylistNamePreview();
});
