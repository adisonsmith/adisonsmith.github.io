// Scrolling photo rows (About Me page).
// Swipe, scroll sideways, or use the arrow buttons under each row.

document.querySelectorAll(".photo-scroller").forEach(function (scroller) {
    var track = scroller.querySelector(".photo-track");
    var controls = scroller.querySelector(".photo-controls");
    var back = controls.querySelector("[data-dir='-1']");
    var next = controls.querySelector("[data-dir='1']");

    function update() {
        var max = track.scrollWidth - track.clientWidth;

        // no arrows needed when every photo already fits
        controls.hidden = max <= 2;
        back.disabled = track.scrollLeft <= 2;
        next.disabled = track.scrollLeft >= max - 2;
    }

    [back, next].forEach(function (button) {
        button.addEventListener("click", function () {
            track.scrollBy({ left: button.dataset.dir * track.clientWidth * 0.75 });
        });
    });

    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    window.addEventListener("load", update);
    update();
});
