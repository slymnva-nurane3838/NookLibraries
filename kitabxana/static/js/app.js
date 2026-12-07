
document.addEventListener('DOMContentLoaded', function () {
    const dropdown = document.querySelector('.profile-dropdown');
    const toggle = document.getElementById('profileToggle');

    if (!dropdown || !toggle) return;

    toggle.addEventListener('click', function (event) {
        event.stopPropagation();

        dropdown.classList.toggle('open');

        toggle.setAttribute(
            'aria-expanded',
            dropdown.classList.contains('open')
        );
    });

    document.addEventListener('click', function (event) {
        if (!dropdown.contains(event.target)) {
            dropdown.classList.remove('open');
            toggle.setAttribute('aria-expanded', 'false');
        }
    });

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
            dropdown.classList.remove('open');
            toggle.setAttribute('aria-expanded', 'false');
        }
    });
});



/* ==============================
   DASHBOARD MODAL PƏNCƏRƏLƏRİ
============================== */

document.addEventListener("DOMContentLoaded", function () {

    const kitabModal = document.getElementById("kitabModal");
    const muellifModal = document.getElementById("muellifModal");
    const janrModal = document.getElementById("janrModal");

    const kitabAc = document.getElementById("kitabModalAc");
    const kitabAc2 = document.getElementById("kitabModalAc2");
    const muellifAc = document.getElementById("muellifModalAc");
    const janrAc = document.getElementById("janrModalAc");

    const kitabBagla = document.getElementById("kitabModalBagla");
    const muellifBagla = document.getElementById("muellifModalBagla");
    const janrBagla = document.getElementById("janrModalBagla");

    if (kitabAc && kitabModal) {
        kitabAc.addEventListener("click", function (e) {
            e.preventDefault();
            kitabModal.classList.add("active");
        });
    }

    if (kitabAc2 && kitabModal) {
        kitabAc2.addEventListener("click", function (e) {
            e.preventDefault();
            kitabModal.classList.add("active");
        });
    }

    if (muellifAc && muellifModal) {
        muellifAc.addEventListener("click", function (e) {
            e.preventDefault();
            muellifModal.classList.add("active");
        });
    }

    if (janrAc && janrModal) {
        janrAc.addEventListener("click", function (e) {
            e.preventDefault();
            janrModal.classList.add("active");
        });
    }

    if (kitabBagla && kitabModal) {
        kitabBagla.addEventListener("click", function () {
            kitabModal.classList.remove("active");
        });
    }

    if (muellifBagla && muellifModal) {
        muellifBagla.addEventListener("click", function () {
            muellifModal.classList.remove("active");
        });
    }

    if (janrBagla && janrModal) {
        janrBagla.addEventListener("click", function () {
            janrModal.classList.remove("active");
        });
    }

});
