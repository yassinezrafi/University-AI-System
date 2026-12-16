(function () {
    const btn = document.getElementById('favoriteBtn');
    if (!btn) return;

    const carId = btn.dataset.carId;
    const storageKey = 'carspot_favorites';

    function getFavorites() {
        try {
            return JSON.parse(localStorage.getItem(storageKey)) || [];
        } catch {
            return [];
        }
    }

    function render() {
        const isFav = getFavorites().includes(carId);
        btn.classList.toggle('btn-danger', isFav);
        btn.classList.toggle('btn-outline-danger', !isFav);
        btn.innerHTML = isFav ? '&#9829; Favorited' : '&#9825; Add to Favorites';
    }

    btn.addEventListener('click', function () {
        const favs = getFavorites();
        const idx = favs.indexOf(carId);
        if (idx === -1) {
            favs.push(carId);
        } else {
            favs.splice(idx, 1);
        }
        localStorage.setItem(storageKey, JSON.stringify(favs));
        render();
    });

    render();
})();
