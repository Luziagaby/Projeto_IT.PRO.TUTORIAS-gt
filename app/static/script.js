document.addEventListener('DOMContentLoaded', function () {
    const campoBusca = document.querySelector('input[name="q"]');
    if (campoBusca) {
        campoBusca.addEventListener('keydown', function (evento) {
            if (evento.key === 'Enter') this.form.submit();
        });
    }
});
