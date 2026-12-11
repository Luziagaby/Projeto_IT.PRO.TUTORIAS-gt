document.addEventListener('DOMContentLoaded', function () {
    const csrf = document.getElementById('script-visualizacoes').dataset.csrf;

    function registrar(url) {
        fetch(url, { method: 'POST', headers: { 'X-CSRFToken': csrf }, keepalive: true });
    }

    // Links "Assistir no YouTube" e "Ver"
    document.querySelectorAll('a[data-contar]').forEach((link) => {
        link.addEventListener('click', () => registrar(link.dataset.contar));
    });

    // Players incorporados: conta quando o vídeo começa a tocar (uma vez por carregamento da página)
    const players = Array.from(document.querySelectorAll('iframe[data-contar]'));
    const conectados = new Set();
    const contados = new Set();

    window.addEventListener('message', (evento) => {
        if (evento.origin !== 'https://www.youtube-nocookie.com') return;
        const player = players.find((p) => p.contentWindow === evento.source);
        if (!player) return;

        let mensagem;
        try { mensagem = JSON.parse(evento.data); } catch (erro) { return; }
        conectados.add(player);

        const info = mensagem.info;
        const estado = mensagem.event === 'onStateChange' ? info : info && info.playerState;
        if (estado === 1 && !contados.has(player)) {  // 1 = reproduzindo
            contados.add(player);
            registrar(player.dataset.contar);
        }
    });

    // Pede ao player que informe seu estado, até ele responder
    setInterval(() => {
        players.filter((p) => !conectados.has(p)).forEach((p) => {
            p.contentWindow.postMessage(
                JSON.stringify({ event: 'listening', id: p.dataset.contar, channel: 'widget' }),
                'https://www.youtube-nocookie.com'
            );
        });
    }, 1000);
});
