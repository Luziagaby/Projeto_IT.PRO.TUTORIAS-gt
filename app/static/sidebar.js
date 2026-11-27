document.addEventListener('DOMContentLoaded', function () {
    const sidebar = document.getElementById('sidebar');
    if (!sidebar) return;

    sidebar.querySelectorAll('.sidebar-toggle').forEach((botao) => {
        botao.addEventListener('click', () => {
            const aberto = botao.getAttribute('aria-expanded') === 'true';
            botao.setAttribute('aria-expanded', String(!aberto));
            const sublista = document.getElementById(botao.getAttribute('aria-controls'));
            if (sublista) sublista.hidden = aberto;
        });
    });

    const filtro = document.getElementById('sidebar-filtro');
    if (!filtro) return;
    filtro.addEventListener('input', () => {
        const termo = filtro.value.trim().toLocaleLowerCase('pt-BR');
        sidebar.querySelectorAll('.sidebar-item').forEach((item) => {
            const sublista = item.querySelector('.sidebar-sublista');
            const toggle = item.querySelector('.sidebar-toggle');
            const casaCategoria = (item.dataset.texto || '').includes(termo);
            let algumaSub = false;
            item.querySelectorAll('.sidebar-subitem').forEach((sub) => {
                const casaSub = (sub.dataset.texto || '').includes(termo);
                sub.hidden = Boolean(termo) && !casaCategoria && !casaSub;
                if (termo && casaSub) algumaSub = true;
            });
            item.hidden = Boolean(termo) && !casaCategoria && !algumaSub;
            if (termo && sublista && !item.hidden) {
                sublista.hidden = false;
                if (toggle) toggle.setAttribute('aria-expanded', 'true');
            }
        });
    });
});
