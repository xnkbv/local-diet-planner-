/* ============================================
   RIDE FOR ROOTS — Main JS
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

  // ---- NAV SCROLL ----
  const nav = document.querySelector('.nav');
  if (nav) {
    window.addEventListener('scroll', () => {
      nav.classList.toggle('scrolled', window.scrollY > 60);
    }, { passive: true });
  }

  // ---- SCROLL REVEAL ----
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.classList.add('visible', 'is-visible');
        // stagger children with .fade-up
        const children = e.target.querySelectorAll('.fade-up');
        children.forEach((child, i) => {
          setTimeout(() => child.classList.add('visible'), i * 120);
        });
      }
    });
  }, { threshold: 0.12 });

  document.querySelectorAll('.fade-up, .activity-section, .mosaic-item, .year-card, .portrait-card').forEach(el => {
    observer.observe(el);
  });

  // ---- HERO PARALLAX ----
  const heroBg = document.querySelector('.hero-bg');
  if (heroBg) {
    window.addEventListener('scroll', () => {
      const y = window.scrollY;
      heroBg.style.transform = `scale(1.05) translateY(${y * 0.3}px)`;
    }, { passive: true });
  }

  // ---- HORIZONTAL SCROLL (drag) ----
  const track = document.querySelector('.hscroll-track-wrap');
  if (track) {
    let isDown = false, startX, scrollLeft;

    track.addEventListener('mousedown', e => {
      isDown = true;
      track.style.cursor = 'grabbing';
      startX = e.pageX - track.offsetLeft;
      scrollLeft = track.scrollLeft;
    });

    track.addEventListener('mouseleave', () => { isDown = false; track.style.cursor = 'grab'; });
    track.addEventListener('mouseup', () => { isDown = false; track.style.cursor = 'grab'; });
    track.addEventListener('mousemove', e => {
      if (!isDown) return;
      e.preventDefault();
      const x = e.pageX - track.offsetLeft;
      track.scrollLeft = scrollLeft - (x - startX) * 1.5;
    });

    // Arrow nav
    const prevBtn = document.querySelector('.hscroll-btn.prev');
    const nextBtn = document.querySelector('.hscroll-btn.next');
    const cardWidth = 500;

    if (prevBtn) prevBtn.addEventListener('click', () => {
      track.scrollBy({ left: -cardWidth, behavior: 'smooth' });
    });
    if (nextBtn) nextBtn.addEventListener('click', () => {
      track.scrollBy({ left: cardWidth, behavior: 'smooth' });
    });

    // Wheel horizontal scroll
    track.addEventListener('wheel', e => {
      e.preventDefault();
      track.scrollBy({ left: e.deltaY * 2, behavior: 'smooth' });
    }, { passive: false });
  }

  // ---- SCHEDULE TABS ----
  const tabs = document.querySelectorAll('.schedule-tab');
  tabs.forEach(tab => {
    tab.addEventListener('click', () => {
      tabs.forEach(t => t.classList.remove('active'));
      tab.classList.add('active');
      // Filter rows by day
      const day = tab.dataset.day;
      document.querySelectorAll('.schedule-row').forEach(row => {
        if (!day || day === 'all' || row.dataset.day === day) {
          row.style.display = 'grid';
        } else {
          row.style.display = 'none';
        }
      });
    });
  });

  // ---- GALLERY FILTER ----
  const filterBtns = document.querySelectorAll('.filter-btn');
  filterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      filterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const cat = btn.dataset.filter;
      document.querySelectorAll('.gallery-item').forEach(item => {
        if (cat === 'all' || item.dataset.cat === cat) {
          item.style.opacity = '1';
          item.style.pointerEvents = 'auto';
        } else {
          item.style.opacity = '0.25';
          item.style.pointerEvents = 'none';
        }
      });
    });
  });

  // ---- LIGHTBOX ----
  const lightbox = document.querySelector('.lightbox');
  const galleryItems = document.querySelectorAll('.gallery-item');
  let currentIdx = 0;

  if (lightbox) {
    galleryItems.forEach((item, i) => {
      item.addEventListener('click', () => {
        currentIdx = i;
        openLightbox(i);
      });
    });

    function openLightbox(idx) {
      lightbox.classList.add('open');
      document.body.style.overflow = 'hidden';
      updateLightboxBg(idx);
    }

    function closeLightbox() {
      lightbox.classList.remove('open');
      document.body.style.overflow = '';
    }

    function updateLightboxBg(idx) {
      const lb = lightbox.querySelector('.lightbox-img-bg');
      if (lb && galleryItems[idx]) {
        const srcBg = galleryItems[idx].querySelector('.gallery-item-bg');
        if (srcBg) lb.style.background = window.getComputedStyle(srcBg).background;
      }
    }

    const closeBtn = lightbox.querySelector('.lightbox-close');
    if (closeBtn) closeBtn.addEventListener('click', closeLightbox);

    const prevBtn = lightbox.querySelector('.lightbox-prev');
    const nextBtn = lightbox.querySelector('.lightbox-next');

    if (prevBtn) prevBtn.addEventListener('click', () => {
      currentIdx = (currentIdx - 1 + galleryItems.length) % galleryItems.length;
      updateLightboxBg(currentIdx);
    });

    if (nextBtn) nextBtn.addEventListener('click', () => {
      currentIdx = (currentIdx + 1) % galleryItems.length;
      updateLightboxBg(currentIdx);
    });

    lightbox.addEventListener('click', e => {
      if (e.target === lightbox) closeLightbox();
    });

    document.addEventListener('keydown', e => {
      if (!lightbox.classList.contains('open')) return;
      if (e.key === 'Escape') closeLightbox();
      if (e.key === 'ArrowLeft' && prevBtn) prevBtn.click();
      if (e.key === 'ArrowRight' && nextBtn) nextBtn.click();
    });
  }

  // ---- HERO TILT (subtle mouse parallax) ----
  const heroContent = document.querySelector('.hero-content');
  const heroMountains = document.querySelector('.hero-mountains');
  if (heroContent) {
    document.querySelector('.hero')?.addEventListener('mousemove', e => {
      const x = (e.clientX / window.innerWidth - 0.5) * 12;
      const y = (e.clientY / window.innerHeight - 0.5) * 6;
      heroContent.style.transform = `translate(${x * 0.4}px, ${y * 0.3}px)`;
      if (heroMountains) heroMountains.style.transform = `translateX(${x * 0.8}px)`;
    });
  }

  // ---- SMOOTH ANCHOR SCROLL ----
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const target = document.querySelector(a.getAttribute('href'));
      if (target) {
        e.preventDefault();
        target.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    });
  });

  // ---- COUNTER ANIMATION ----
  const stats = document.querySelectorAll('.stat-num');
  const statObserver = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el = entry.target;
        const end = parseInt(el.dataset.count || el.textContent);
        const suffix = el.dataset.suffix || '';
        let count = 0;
        const duration = 1500;
        const step = end / (duration / 16);
        const timer = setInterval(() => {
          count = Math.min(count + step, end);
          el.textContent = Math.round(count) + suffix;
          if (count >= end) clearInterval(timer);
        }, 16);
        statObserver.unobserve(el);
      }
    });
  }, { threshold: 0.5 });

  stats.forEach(s => {
    const val = s.textContent;
    s.dataset.count = parseInt(val);
    s.dataset.suffix = val.replace(/[0-9]/g, '');
    s.textContent = '0' + s.dataset.suffix;
    statObserver.observe(s);
  });

  // ---- MOBILE NAV ----
  const hamburger = document.querySelector('.nav-hamburger');
  const mobileNav = document.querySelector('.mobile-nav');
  if (hamburger && mobileNav) {
    hamburger.addEventListener('click', () => {
      mobileNav.classList.toggle('open');
      document.body.style.overflow = mobileNav.classList.contains('open') ? 'hidden' : '';
    });
  }

  // ---- CURSOR CUSTOM (desktop only) ----
  if (window.innerWidth > 1024) {
    const cursor = document.createElement('div');
    cursor.className = 'custom-cursor';
    cursor.innerHTML = '<div class="cursor-dot"></div><div class="cursor-ring"></div>';
    document.body.appendChild(cursor);

    const dot = cursor.querySelector('.cursor-dot');
    const ring = cursor.querySelector('.cursor-ring');
    let cx = 0, cy = 0, rx = 0, ry = 0;

    document.addEventListener('mousemove', e => { cx = e.clientX; cy = e.clientY; });

    function animateCursor() {
      rx += (cx - rx) * 0.15;
      ry += (cy - ry) * 0.15;
      dot.style.transform = `translate(${cx}px, ${cy}px)`;
      ring.style.transform = `translate(${rx}px, ${ry}px)`;
      requestAnimationFrame(animateCursor);
    }
    animateCursor();

    document.querySelectorAll('a, button, .mosaic-item, .gallery-item, .year-card').forEach(el => {
      el.addEventListener('mouseenter', () => cursor.classList.add('hover'));
      el.addEventListener('mouseleave', () => cursor.classList.remove('hover'));
    });
  }

});
