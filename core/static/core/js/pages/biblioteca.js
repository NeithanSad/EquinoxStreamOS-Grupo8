function initLibraryFilters() {
    document.querySelectorAll('.filter-tab').forEach((tab) => {
        tab.addEventListener('click', () => {
            document.querySelectorAll('.filter-tab').forEach((item) => item.classList.remove('active'));
            tab.classList.add('active');
        });
    });
}

document.addEventListener('DOMContentLoaded', initLibraryFilters);
