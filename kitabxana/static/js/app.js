
(function () {
    var root = document.documentElement;
    var appName = document.body.dataset.app || 'app';
    var key = 'theme-' + appName;

    // Səhifə açılarkən rejimi yaddaşdan götür
    try {
        var savedTheme = localStorage.getItem(key);

        if (savedTheme) {
            root.dataset.theme = savedTheme;
        } else {
            root.dataset.theme = 'light';
        }
    } catch (e) {
        root.dataset.theme = 'light';
    }

    // Dark Mode / Light Mode düyməsi
    document.querySelectorAll('[data-theme-toggle]').forEach(function (button) {

        button.addEventListener('click', function () {

            var currentTheme = root.dataset.theme || 'light';

            var newTheme = currentTheme === 'dark' ? 'light' : 'dark';

            root.dataset.theme = newTheme;

            try {
                localStorage.setItem(key, newTheme);
            } catch (e) {}

        });

    });

    // Mobil menyu
    document.querySelectorAll('[data-burger]').forEach(function (button) {

        button.addEventListener('click', function () {
            document.body.classList.toggle('nav-open');
        });

    });

    document.addEventListener('click', function (event) {

        if (
            document.body.classList.contains('nav-open') &&
            !event.target.closest('.sb,[data-burger]')
        ) {
            document.body.classList.remove('nav-open');
        }

    });

    // Cədvəl axtarışı və filtr
    document.querySelectorAll('[data-table]').forEach(function (table) {

        var id = table.dataset.table;
        var search = document.querySelector('[data-search="' + id + '"]');
        var chips = document.querySelectorAll('[data-chip="' + id + '"]');
        var status = 'all';

        function runFilter() {

            var value = (search && search.value || '').toLowerCase();

            table.querySelectorAll('tbody tr').forEach(function (row) {

                var matches =
                    (!value || row.textContent.toLowerCase().indexOf(value) > -1) &&
                    (status === 'all' || row.dataset.status === status);

                row.hidden = !matches;

            });

        }

        if (search) {
            search.addEventListener('input', runFilter);
        }

        chips.forEach(function (chip) {

            chip.addEventListener('click', function () {

                chips.forEach(function (item) {
                    item.setAttribute('aria-pressed', 'false');
                });

                chip.setAttribute('aria-pressed', 'true');

                status = chip.dataset.value;

                runFilter();

            });

        });

        table.querySelectorAll('th[data-sort]').forEach(function (th) {

            th.addEventListener('click', function () {

                var index = [].indexOf.call(th.parentNode.children, th);
                var tbody = table.querySelector('tbody');
                var rows = [].slice.call(tbody.rows);

                var direction = th.dataset.dir === 'asc' ? -1 : 1;

                th.dataset.dir = direction === 1 ? 'asc' : 'desc';

                rows.sort(function (a, b) {

                    var x = a.cells[index].dataset.v || a.cells[index].textContent;
                    var y = b.cells[index].dataset.v || b.cells[index].textContent;

                    var nx = parseFloat(x);
                    var ny = parseFloat(y);

                    return (
                        isNaN(nx) || isNaN(ny)
                            ? x.localeCompare(y)
                            : nx - ny
                    ) * direction;

                });

                rows.forEach(function (row) {
                    tbody.appendChild(row);
                });

            });

        });

    });

    // Hamısını seç
    document.querySelectorAll('[data-all]').forEach(function (checkbox) {

        checkbox.addEventListener('change', function () {

            checkbox.closest('table')
                .querySelectorAll('tbody input[type=checkbox]')
                .forEach(function (item) {
                    item.checked = checkbox.checked;
                });

        });

    });

    // Tablar
    document.querySelectorAll('[data-tabs]').forEach(function (wrapper) {

        var buttons = wrapper.querySelectorAll('.tabs button');
        var panels = wrapper.querySelectorAll('[data-panel]');

        buttons.forEach(function (button, index) {

            button.addEventListener('click', function () {

                buttons.forEach(function (item) {
                    item.setAttribute('aria-selected', 'false');
                });

                button.setAttribute('aria-selected', 'true');

                panels.forEach(function (panel, panelIndex) {
                    panel.hidden = panelIndex !== index;
                });

            });

        });

    });

    // Toggle düymələri
    document.querySelectorAll('.tg').forEach(function (toggle) {

        toggle.addEventListener('click', function () {

            toggle.setAttribute(
                'aria-checked',
                toggle.getAttribute('aria-checked') === 'true' ? 'false' : 'true'
            );

        });

    });

    // Demo formalar
    document.querySelectorAll('form[data-demo]').forEach(function (form) {

        form.addEventListener('submit', function (event) {

            event.preventDefault();

            var button = form.querySelector('[type=submit]');

            if (button) {

                var oldText = button.textContent;

                button.textContent = 'Saved';

                setTimeout(function () {
                    button.textContent = oldText;
                }, 1400);

            }

        });

    });

})();


// MODALLAR
document.addEventListener('DOMContentLoaded', function () {

    function modalQur(openId, modalId, closeId) {

        var openButton = document.getElementById(openId);
        var modal = document.getElementById(modalId);
        var closeButton = document.getElementById(closeId);

        if (!modal) return;

        if (openButton) {

            openButton.addEventListener('click', function (event) {
                event.preventDefault();
                modal.classList.add('active');
            });

        }

        if (closeButton) {

            closeButton.addEventListener('click', function () {
                modal.classList.remove('active');
            });

        }

        modal.addEventListener('click', function (event) {

            if (event.target === modal) {
                modal.classList.remove('active');
            }

        });

    }

    modalQur('muellifModalAc', 'muellifModal', 'muellifModalBagla');

    modalQur('janrModalAc', 'janrModal', 'janrModalBagla');

    modalQur('kitabModalAc', 'kitabModal', 'kitabModalBagla');

});
