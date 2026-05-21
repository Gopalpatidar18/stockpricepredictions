document.addEventListener('DOMContentLoaded', () => {
    const cards = document.querySelectorAll('.stat-card');
    cards.forEach((card, idx) => {
        card.style.opacity = '0'; card.style.transform = 'translateY(20px)';
        setTimeout(() => { card.style.opacity = '1'; card.style.transform = 'translateY(0)'; }, idx * 150);
    });
    setTimeout(() => { document.querySelectorAll('.alert').forEach(a => { const b=a.querySelector('.btn-close'); if(b) b.click(); }); }, 5000);
});
