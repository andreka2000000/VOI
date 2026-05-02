// ========== ЗАГРУЗКА НОВОСТЕЙ ИЗ БЭКЕНДА ==========
async function loadNews() {
    const container = document.getElementById('news-container');
    const errorEl = document.getElementById('news-error');
    
    if (!container) return;
    
    try {
        // Запрос к нашему Python бэкенду
        const response = await fetch('/api/news');
        
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }
        
        const news = await response.json();
        
        if (!news || news.length === 0) {
            container.innerHTML = '<p>Новостей пока нет. Загляните позже!</p>';
            return;
        }
        
        // Генерируем карточки (ровно 3 в ряд благодаря CSS grid)
        container.innerHTML = news.map(item => `
            <article class="news-card">
                ${item.image ? `<img src="${item.image}" alt="Новость" loading="lazy" onerror="this.src='/static/images/placeholder.jpg'">` : 
                                `<div style="height:180px; background:#ccc; display:flex; align-items:center; justify-content:center;">📷 Нет фото</div>`}
                <div class="news-content">
                    <div class="news-date">📅 ${item.date}</div>
                    <h3>${escapeHtml(item.title)}</h3>
                    <p>${escapeHtml(item.text)}</p>
                    <a href="${item.vk_url}" target="_blank" rel="noopener noreferrer" style="display:inline-block; margin-top:10px; color:var(--primary);">→ Читать в VK</a>
                </div>
            </article>
        `).join('');
        
    } catch (error) {
        console.error('Ошибка загрузки новостей:', error);
        if (errorEl) errorEl.style.display = 'block';
        if (container) container.innerHTML = '<p>⚠️ Не удалось загрузить новости. Проверьте соединение или зайдите позже.</p>';
    }
}

// Простая защита от XSS
function escapeHtml(str) {
    if (!str) return '';
    return str
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#39;');
}

// ========== НАВИГАЦИЯ ==========
function setActiveLink(sectionId) {
    document.querySelectorAll('.nav-link, .logo-link').forEach(link => {
        link.classList.remove('active');
        if (link.dataset && link.dataset.section === sectionId) {
            link.classList.add('active');
        }
    });
}

// Обработка ссылок
document.querySelectorAll('.nav-link, .logo-link').forEach(link => {
    link.addEventListener('click', (e) => {
        const sectionId = link.dataset.section;
        if (sectionId) {
            setActiveLink(sectionId);
        }
        const nav = document.getElementById('main-nav');
        const burger = document.getElementById('burger');
        if (nav && burger) {
            nav.classList.remove('open');
            burger.setAttribute('aria-expanded', 'false');
        }
    });
});

// Бургер-меню
const burger = document.getElementById('burger');
const nav = document.getElementById('main-nav');
if (burger && nav) {
    burger.addEventListener('click', () => {
        const expanded = burger.getAttribute('aria-expanded') === 'true';
        burger.setAttribute('aria-expanded', !expanded);
        nav.classList.toggle('open');
    });
}

// Загрузка при старте
window.addEventListener('DOMContentLoaded', () => {
    loadNews();
    const yearSpan = document.getElementById('current-year');
    if (yearSpan) {
        yearSpan.textContent = new Date().getFullYear();
    }
    
    const hash = window.location.hash.substring(1) || 'home';
    setActiveLink(hash);
});