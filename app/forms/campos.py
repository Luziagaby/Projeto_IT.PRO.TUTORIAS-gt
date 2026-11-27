from markupsafe import Markup
from wtforms import PasswordField
from wtforms.widgets import PasswordInput

SCRIPT = """
<script>
(function () {
  var campo = document.getElementById("__ID__");
  var botao = document.getElementById("toggle-__ID__");
  botao.addEventListener("click", function () {
    var mostrando = campo.type === "text";
    campo.type = mostrando ? "password" : "text";
    botao.textContent = mostrando ? "👁️" : "🙈";
    botao.setAttribute("aria-label", mostrando ? "Mostrar senha" : "Ocultar senha");
  });
})();
</script>
"""

class SenhaOculta(PasswordInput):
    def __call__(self, field, **kwargs):
        kwargs.setdefault("class", "form-control")
        input_html = super().__call__(field, **kwargs)
        botao = (
            f'<button type="button" class="btn btn-putline-secondary"'
            f'id "toggle-{field.id}" aria-label="Mostrar Senha>👁️</button>"')

class SenhaField(PasswordField):
    widget = SenhaOculta()

        
    