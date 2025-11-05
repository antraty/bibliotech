document.addEventListener('DOMContentLoaded', function () {
    // Fonction pour initialiser un slider
    function initSlider(sliderClass, visibleCount) {
        const sliderContainer = document.querySelectorAll('.' + sliderClass);
        const totalItems = sliderContainer.length;
        let currentIndex = 0;

        function updateDisplay() {
            sliderContainer.forEach((item, index) => {
                if (index >= currentIndex && index < currentIndex + visibleCount) {
                    item.style.display = 'block';
                } else {
                    item.style.display = 'none';
                }
            });
        }

        // Initialiser l'affichage
        updateDisplay();

        // Gérer les boutons
        document.querySelector(`.prev-btn[data-slider="${sliderClass}"]`).addEventListener('click', () => {
            if (currentIndex - visibleCount >= 0) {
                currentIndex -= visibleCount;
                updateDisplay();
            }
        });

        document.querySelector(`.next-btn[data-slider="${sliderClass}"]`).addEventListener('click', () => {
            if (currentIndex + visibleCount < totalItems) {
                currentIndex += visibleCount;
                updateDisplay();
            }
        });
    }

    // Initialiser les sliders
    initSlider('popular-slider', 6);
    initSlider('article-slider', 4);
    initSlider('audio-slider', 6);
});


