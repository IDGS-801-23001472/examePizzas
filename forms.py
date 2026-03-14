from wtforms import Form, StringField, IntegerField, SelectField, HiddenField, SelectMultipleField, RadioField, validators
from wtforms.widgets import ListWidget, CheckboxInput


class MultiCheckboxField(SelectMultipleField):
    widget = ListWidget(prefix_label=False)
    option_widget = CheckboxInput()


class PedidoPizzaForm(Form):
    nombre = StringField(
        "Nombre",
        [validators.DataRequired(message="El nombre es requerido")]
    )

    direccion = StringField(
        "Dirección",
        [validators.DataRequired(message="La dirección es requerida")]
    )

    telefono = StringField(
        "Teléfono",
        [
            validators.DataRequired(message="El teléfono es requerido"),
            validators.Length(min=10, max=10, message="Deben ser 10 dígitos"),
        ],
    )

    dia = SelectField(
        "Día",
        coerce=int,
        validators=[validators.DataRequired(message="El día es requerido")]
    )

    mes = SelectField(
        "Mes",
        coerce=int,
        validators=[validators.DataRequired(message="El mes es requerido")]
    )

    anio = SelectField(
        "Año",
        coerce=int,
        validators=[validators.DataRequired(message="El año es requerido")]
    )

    tamano = RadioField(
        "Tamaño",
        choices=[
            ("chica", "Chica $40"),
            ("mediana", "Mediana $80"),
            ("grande", "Grande $120")
        ],
        validators=[validators.DataRequired(message="El tamaño es requerido")]
    )

    ingredientes = MultiCheckboxField(
        "Ingredientes",
        choices=[
            ("jamon", "Jamón $10"),
            ("pina", "Piña $10"),
            ("champinones", "Champiñones $10")
        ]
    )

    cantidad = IntegerField(
        "Cantidad",
        [
            validators.DataRequired(message="La cantidad es requerida"),
            validators.NumberRange(min=1, message="La cantidad debe ser mayor a 0")
        ]
    )

    detalle_id = HiddenField("Detalle")


class ReporteForm(Form):
    dia_semana = SelectField(
        "Día de la semana",
        choices=[
            ("lunes", "Lunes"),
            ("martes", "Martes"),
            ("miercoles", "Miércoles"),
            ("jueves", "Jueves"),
            ("viernes", "Viernes"),
            ("sabado", "Sábado"),
            ("domingo", "Domingo")
        ],
        validators=[validators.DataRequired(message="El día es requerido")]
    )

    mes_nombre = SelectField(
        "Mes",
        choices=[
            ("enero", "Enero"),
            ("febrero", "Febrero"),
            ("marzo", "Marzo"),
            ("abril", "Abril"),
            ("mayo", "Mayo"),
            ("junio", "Junio"),
            ("julio", "Julio"),
            ("agosto", "Agosto"),
            ("septiembre", "Septiembre"),
            ("octubre", "Octubre"),
            ("noviembre", "Noviembre"),
            ("diciembre", "Diciembre")
        ],
        validators=[validators.DataRequired(message="El mes es requerido")]
    )