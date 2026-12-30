// Scrolling rows: photos on the About Me page, project cards on the homepage.
// Swipe, scroll sideways, or use the arrow buttons.
// data-step is how much of the row each click moves (1 = everything showing).

document.querySelectorAll(".photo-scroller").forEach(function (scroller) {
    var track = scroller.querySelector(".photo-track");
    var controls = scroller.querySelector(".photo-controls");
    var back = controls.querySelector("[data-dir='-1']");
    var next = controls.querySelector("[data-dir='1']");

    var step = parseFloat(scroller.dataset.step) || 0.75;

    function update() {
        var max = track.scrollWidth - track.clientWidth;

        // no arrows needed when every photo already fits
        controls.hidden = max <= 2;
        back.disabled = track.scrollLeft <= 2;
        next.disabled = track.scrollLeft >= max - 2;
    }

    [back, next].forEach(function (button) {
        button.addEventListener("click", function () {
            track.scrollBy({ left: button.dataset.dir * track.clientWidth * step });
        });
    });

    track.addEventListener("scroll", update, { passive: true });
    window.addEventListener("resize", update);
    window.addEventListener("load", update);
    update();
});
