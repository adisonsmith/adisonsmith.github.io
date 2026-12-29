// Projects page filter.
// Each button's data-filter is matched against the data-tags on each project card.
// To tag a project, edit data-tags in projects.html (separate tags with spaces).

(function () {
    var buttons = Array.from(document.querySelectorAll(".filter-button"));
    var cards = Array.from(document.querySelectorAll(".project-card"));
    var status = document.querySelector(".filter-status");

    if (!buttons.length) return;

    function applyFilter(tag) {
        // an unknown tag shows everything
        if (!buttons.some(function (b) { return b.dataset.filter === tag; })) tag = "all";

        var shown = 0;

        cards.forEach(function (card) {
            var match = tag === "all" || card.dataset.tags.split(" ").includes(tag);
            card.hidden = !match;
            if (match) shown++;
        });

        buttons.forEach(function (b) {
            b.setAttribute("aria-pressed", b.dataset.filter === tag ? "true" : "false");
        });

        status.textContent = tag === "all"
            ? "Showing all " + cards.length + " projects"
            : "Showing " + shown + " of " + cards.length + " projects";

        return tag;
    }

    buttons.forEach(function (b) {
        b.addEventListener("click", function () {
            // clicking the active tag again clears it
            var active = b.getAttribute("aria-pressed") === "true";
            var tag = applyFilter(active ? "all" : b.dataset.filter);

            // keep the tag in the address, so it survives the back button and can be linked to
            history.replaceState(null, "", tag === "all" ? location.pathname : "#" + tag);
        });
    });

    function fromAddress() { applyFilter(location.hash.slice(1)); }

    window.addEventListener("hashchange", fromAddress);
    fromAddress();
})();
