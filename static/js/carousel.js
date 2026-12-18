document.addEventListener('DOMContentLoaded', function () {
    const images = [
        "/static/image/iPhone.jpeg",
        "/static/image/iPad.jpeg",
        "/static/image/Apple%20Watch.jpeg",
        "/static/image/AirPods.jpeg",
        "/static/image/MacBook.jpeg"
    ];

    let currentIndex = 0;
    const imgElement = document.getElementById('carousel-img');
    const prevBtn = document.getElementById('prevBtn');
    const nextBtn = document.getElementById('nextBtn');

    function showImage(index) {
        imgElement.src = images[index];
    }

    function nextImage() {
        currentIndex = (currentIndex + 1) % images.length;
        showImage(currentIndex);
    }

    function prevImage() {
        currentIndex = (currentIndex - 1 + images.length) % images.length;
        showImage(currentIndex);
    }

    nextBtn.addEventListener('click', nextImage);
    prevBtn.addEventListener('click', prevImage);

    // 自動輪播
    setInterval(nextImage, 5000);
});
