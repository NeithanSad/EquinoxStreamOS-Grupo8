const MENU_ICON = '<svg class="icon-line" width="20" height="20" viewBox="0 0 24 24"><path d="M4 7h16"/><path d="M4 12h16"/><path d="M4 17h16"/></svg>';
const CLOSE_ICON = '<svg class="icon-line" width="20" height="20" viewBox="0 0 24 24"><path d="M18 6 6 18"/><path d="m6 6 12 12"/></svg>';

function setMobileNavState(open) {
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('mobOverlay');
    const button = document.getElementById('mobToggle');

    if (!sidebar || !overlay || !button) {
        return;
    }

    sidebar.classList.toggle('open', open);
    overlay.style.display = open ? 'block' : 'none';
    button.innerHTML = open ? CLOSE_ICON : MENU_ICON;
}

function initMobileSidebar() {
    const toggle = document.getElementById('mobToggle');
    const overlay = document.getElementById('mobOverlay');
    if (!toggle || !overlay) {
        return;
    }

    toggle.addEventListener('click', () => {
        const sidebar = document.getElementById('sidebar');
        const isOpen = sidebar ? !sidebar.classList.contains('open') : false;
        setMobileNavState(isOpen);
    });

    overlay.addEventListener('click', () => setMobileNavState(false));
}

function initAutoDismissMessages() {
    setTimeout(() => {
        document.querySelectorAll('.msg').forEach((message) => {
            message.style.transition = 'opacity .5s, transform .5s';
            message.style.opacity = '0';
            message.style.transform = 'translateY(-8px)';
            setTimeout(() => message.remove(), 500);
        });
    }, 5000);
}

document.addEventListener('DOMContentLoaded', () => {
    initMobileSidebar();
    initAutoDismissMessages();
});
