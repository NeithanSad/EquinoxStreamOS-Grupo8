function showSettingsSection(id, button) {
    document.querySelectorAll('[id^="section-"]').forEach((section) => {
        section.style.display = 'none';
    });

    const target = document.getElementById(`section-${id}`);
    if (target) {
        target.style.display = 'block';
    }

    document.querySelectorAll('.settings-nav-item').forEach((item) => item.classList.remove('active'));
    button.classList.add('active');
}

function initSettingsNav() {
    document.querySelectorAll('.settings-nav-item[data-section]').forEach((button) => {
        button.addEventListener('click', () => {
            const section = button.getAttribute('data-section');
            if (section) {
                showSettingsSection(section, button);
            }
        });
    });
}

document.addEventListener('DOMContentLoaded', initSettingsNav);
