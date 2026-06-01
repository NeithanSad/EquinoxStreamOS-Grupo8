function filterUsersTable() {
    const searchInput = document.getElementById('tableSearch');
    const rows = document.querySelectorAll('#usersTable tbody tr');
    const rowCount = document.getElementById('rowCount');

    if (!searchInput || !rows.length || !rowCount) {
        return;
    }

    const query = searchInput.value.toLowerCase();
    let visible = 0;

    rows.forEach((row) => {
        const match = row.textContent.toLowerCase().includes(query);
        row.style.display = match ? '' : 'none';
        if (match) {
            visible += 1;
        }
    });

    rowCount.textContent = `${visible} registros`;
}

function initUsersSearch() {
    const searchInput = document.getElementById('tableSearch');
    if (!searchInput) {
        return;
    }
    searchInput.addEventListener('input', filterUsersTable);
}

function initUserDeleteConfirm() {
    document.querySelectorAll('form[data-confirm-message]').forEach((form) => {
        form.addEventListener('submit', (event) => {
            const message = form.getAttribute('data-confirm-message') || '¿Continuar?';
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initUsersSearch();
    initUserDeleteConfirm();
});
