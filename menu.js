// Hamburger menu for small screens.
// The button is hidden on wide screens (see "MOBILE MENU" in style.css).

(function () {
    var button = document.querySelector(".menu-toggle");
    var header = document.querySelector(".site-header");

    if (!button || !header) return;

    function setOpen(open) {
        header.classList.toggle("menu-open", open);
        button.setAttribute("aria-expanded", open ? "true" : "false");
        button.setAttribute("aria-label", open ? "Close menu" : "Open menu");
    }

    button.addEventListener("click", function () {
        setOpen(!header.classList.contains("menu-open"));
    });

    // close when a link is tapped, when Escape is pressed, or when tapping outside
    header.querySelectorAll(".main-nav a").forEach(function (link) {
        link.addEventListener("click", function () { setOpen(false); });
    });

    document.addEventListener("keydown", function (e) {
        if (e.key === "Escape") setOpen(false);
    });

    document.addEventListener("click", function (e) {
        if (!header.contains(e.target)) setOpen(false);
    });
})();
