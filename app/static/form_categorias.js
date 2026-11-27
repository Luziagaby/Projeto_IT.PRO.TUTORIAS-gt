// app/static/js/form_categorias.js
// Mostra no select "Subcategoria" só as opções da categoria escolhida.
(function () {
    const categoria = document.getElementById('categoria');
    const subcategoria = document.getElementById('subcategoria');
    const dados = document.getElementById('mapa-categorias');
    if (!categoria || !subcategoria || !dados) return;

    const mapa = JSON.parse(dados.textContent);
    const valorInicial = subcategoria.value; // vem do servidor (edição ou erro de validação)

    function atualizar(valorDesejado) {
        const opcoes = mapa[categoria.value] || [];

        subcategoria.innerHTML = '';
        subcategoria.add(new Option(opcoes.length ? 'Selecione...' : 'Sem subcategoria', ''));
        opcoes.forEach((nome) => subcategoria.add(new Option(nome, nome)));

        subcategoria.value = opcoes.includes(valorDesejado) ? valorDesejado : '';
    }

    categoria.addEventListener('change', () => atualizar(''));
    atualizar(valorInicial);
})();
