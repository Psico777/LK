const swiper = new Swiper('.swiper-container', {
    // ... otras configuraciones de Swiper ...
    navigation: {
        nextEl: '.custom-swiper-button-next',
        prevEl: '.custom-swiper-button-prev',
    },
});

document.addEventListener("DOMContentLoaded", function() {
    // ========================
    // === Carrusel Principal ===
    // ========================
    var heroSwiper = new Swiper('.swiper-container', {
        loop: true,
        autoplay: {
            delay: 3000,
            disableOnInteraction: false,
        },
        pagination: {
            el: '.swiper-pagination',
            clickable: true,
        },
        navigation: {
            nextEl: '.swiper-button-next',
            prevEl: '.swiper-button-prev',
        },
        a11y: {
            prevSlideMessage: 'Slide anterior',
            nextSlideMessage: 'Slide siguiente',
            paginationBulletMessage: 'Ir a la diapositiva {{index}}',
        },
    });

    // ===========================
    // === Carrusel Productos ===
    // ===========================
    var productosSwiper = new Swiper('.productos-swiper', {
        slidesPerView: 4,
        spaceBetween: 20,
        loop: true,
        pagination: {
            el: '.productos-swiper .swiper-pagination',
            clickable: true,
        },
        navigation: {
            nextEl: '.productos-swiper .swiper-button-next',
            prevEl: '.productos-swiper .swiper-button-prev',
        },
        breakpoints: {
            320: {
                slidesPerView: 1,
            },
            480: {
                slidesPerView: 2,
            },
            768: {
                slidesPerView: 3,
            },
            1024: {
                slidesPerView: 4,
            },
        },
        a11y: {
            prevSlideMessage: 'Slide anterior',
            nextSlideMessage: 'Slide siguiente',
            paginationBulletMessage: 'Ir a la diapositiva {{index}}',
        },
    });
});