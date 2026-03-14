from . import pizzas

from flask import render_template, request, redirect, url_for, flash
from datetime import date
from sqlalchemy import func

import forms
from models import db, Clientes, Pizza, Pedido, DetallesPedido, DetalleTemporal


def calcular_precio(tamano, ingredientes):
    precios_base = {
        "chica": 40.0,
        "mediana": 80.0,
        "grande": 120.0
    }

    extras = 0.0

    if ingredientes:
        lista_ingredientes = [i.strip() for i in ingredientes.split(",") if i.strip()]
        extras = len(lista_ingredientes) * 10.0

    return precios_base.get(str(tamano).lower(), 0.0) + extras


def obtener_ingredientes_desde_form():
    ingredientes = request.form.getlist("ingredientes")
    ingredientes = [i for i in ingredientes if i]
    return ", ".join(ingredientes)


def obtener_numero_dia(nombre_dia):
    dias = {
        "lunes": 0,
        "martes": 1,
        "miercoles": 2,
        "miércoles": 2,
        "jueves": 3,
        "viernes": 4,
        "sabado": 5,
        "sábado": 5,
        "domingo": 6
    }
    return dias.get(nombre_dia.lower().strip())


def obtener_numero_mes(nombre_mes):
    meses = {
        "enero": 1,
        "febrero": 2,
        "marzo": 3,
        "abril": 4,
        "mayo": 5,
        "junio": 6,
        "julio": 7,
        "agosto": 8,
        "septiembre": 9,
        "setiembre": 9,
        "octubre": 10,
        "noviembre": 11,
        "diciembre": 12
    }
    return meses.get(nombre_mes.lower().strip())


def obtener_dias_del_mes(mes):
    if mes == 2:
        return 28
    elif mes in [4, 6, 9, 11]:
        return 30
    else:
        return 31


@pizzas.route("/pizzas", methods=["GET"])
def listado():
    create_form = forms.PedidoPizzaForm(request.form)
    nombres_meses = [
        (1, "Enero"), (2, "Febrero"), (3, "Marzo"), (4, "Abril"),
        (5, "Mayo"), (6, "Junio"), (7, "Julio"), (8, "Agosto"),
        (9, "Septiembre"), (10, "Octubre"), (11, "Noviembre"), (12, "Diciembre")
    ]
    create_form.dia.choices = [(i, str(i)) for i in range(1, 32)]
    create_form.mes.choices = nombres_meses
    create_form.anio.choices = [(2024, "2024"), (2025, "2025"), (2026, "2026")]

    detalles_temp = DetalleTemporal.query.all()
    total_temp = sum(d.subtotal for d in detalles_temp)

    nombre = request.args.get("nombre", "")
    direccion = request.args.get("direccion", "")
    telefono = request.args.get("telefono", "")
    dia = request.args.get("dia", "")
    mes = request.args.get("mes", "")
    anio = request.args.get("anio", "")

    create_form.nombre.data = nombre
    create_form.direccion.data = direccion
    create_form.telefono.data = telefono

    if dia:
        create_form.dia.data = int(dia)
    if mes:
        create_form.mes.data = int(mes)
    if anio:
        create_form.anio.data = int(anio)

    hoy = date.today()

    top_clientes = (
        db.session.query(
            func.max(Clientes.nombre).label("nombre"),
            Clientes.telefono,
            func.sum(Pedido.total).label("total")
        )
        .join(Pedido, Pedido.id_cliente == Clientes.id)
        .filter(Pedido.fecha == hoy)
        .group_by(Clientes.telefono)
        .order_by(func.sum(Pedido.total).desc())
        .limit(3)
        .all()
    )

    return render_template(
        "pizzas/index.html",
        form=create_form,
        detalles_temp=detalles_temp,
        total_temp=total_temp,
        nombre=nombre,
        direccion=direccion,
        telefono=telefono,
        dia=dia,
        mes=mes,
        anio=anio,
        top_clientes=top_clientes
    )


@pizzas.route("/pizzas/agregar", methods=["POST"])
def agregar():
    nombre = request.form.get("nombre", "").strip()
    direccion = request.form.get("direccion", "").strip()
    telefono = request.form.get("telefono", "").strip()
    dia = request.form.get("dia", "")
    mes = request.form.get("mes", "")
    anio = request.form.get("anio", "")

    tamano = request.form.get("tamano", "").strip()
    cantidad = request.form.get("cantidad", type=int)
    ingredientes = obtener_ingredientes_desde_form()

    if not tamano:
        flash("El tamaño de la pizza es requerido.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    if not cantidad or cantidad <= 0:
        flash("La cantidad debe ser mayor a 0.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    precio_unitario = calcular_precio(tamano, ingredientes)
    subtotal = precio_unitario * cantidad

    detalle = DetalleTemporal(
        tamano=tamano,
        ingredientes=ingredientes if ingredientes else None,
        cantidad=cantidad,
        subtotal=subtotal
    )

    db.session.add(detalle)
    db.session.commit()

    flash("Pizza agregada correctamente.", "success")
    return redirect(url_for(
        "pizzas.listado",
        nombre=nombre,
        direccion=direccion,
        telefono=telefono,
        dia=dia,
        mes=mes,
        anio=anio
    ))


@pizzas.route("/pizzas/quitar", methods=["POST"])
def quitar():
    detalle_id = request.form.get("detalle_id", type=int)

    nombre = request.form.get("nombre", "").strip()
    direccion = request.form.get("direccion", "").strip()
    telefono = request.form.get("telefono", "").strip()
    dia = request.form.get("dia", "")
    mes = request.form.get("mes", "")
    anio = request.form.get("anio", "")

    detalle = DetalleTemporal.query.filter(DetalleTemporal.id == detalle_id).first()

    if not detalle:
        flash("No se encontró la pizza a eliminar.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    db.session.delete(detalle)
    db.session.commit()

    flash("Pizza eliminada del detalle temporal.", "success")
    return redirect(url_for(
        "pizzas.listado",
        nombre=nombre,
        direccion=direccion,
        telefono=telefono,
        dia=dia,
        mes=mes,
        anio=anio
    ))


@pizzas.route("/pizzas/terminar", methods=["POST"])
def terminar():
    nombre = request.form.get("nombre", "").strip()
    direccion = request.form.get("direccion", "").strip()
    telefono = request.form.get("telefono", "").strip()

    dia = request.form.get("dia", type=int)
    mes = request.form.get("mes", type=int)
    anio = request.form.get("anio", type=int)

    detalles_temp = DetalleTemporal.query.all()

    if not nombre or not direccion or not telefono:
        flash("Los datos del cliente son obligatorios.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    if not detalles_temp:
        flash("Debes agregar al menos una pizza antes de terminar el pedido.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    if not dia or not mes or not anio:
        flash("Debes seleccionar una fecha válida.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    if mes < 1 or mes > 12:
        flash("La fecha seleccionada no es válida.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    max_dias = obtener_dias_del_mes(mes)

    if dia < 1 or dia > max_dias:
        flash("La fecha seleccionada no es válida.", "danger")
        return redirect(url_for(
            "pizzas.listado",
            nombre=nombre,
            direccion=direccion,
            telefono=telefono,
            dia=dia,
            mes=mes,
            anio=anio
        ))

    fecha_pedido = date(anio, mes, dia)

    cliente = db.session.query(Clientes).filter(Clientes.telefono == telefono).first()

    if cliente:
        cliente.nombre = nombre
        cliente.direccion = direccion
    else:
        cliente = Clientes(
            nombre=nombre,
            direccion=direccion,
            telefono=telefono
        )
        db.session.add(cliente)
        db.session.flush()

    pedido = Pedido(
        id_cliente=cliente.id,
        fecha=fecha_pedido,
        total=0.0
    )
    db.session.add(pedido)
    db.session.flush()

    total_pedido = 0.0

    for temp in detalles_temp:
        precio_unitario = temp.subtotal / temp.cantidad if temp.cantidad else 0.0

        pizza = Pizza(
            tamano=temp.tamano,
            ingredientes=temp.ingredientes,
            precio=precio_unitario
        )
        db.session.add(pizza)
        db.session.flush()

        detalle_final = DetallesPedido(
            id_pedido=pedido.id,
            id_pizza=pizza.id,
            cantidad=temp.cantidad,
            subtotal=temp.subtotal
        )
        db.session.add(detalle_final)

        total_pedido += temp.subtotal

    pedido.total = total_pedido

    DetalleTemporal.query.delete()
    db.session.commit()

    flash("Pedido registrado correctamente.", "success")
    return redirect(url_for("pizzas.listado"))


@pizzas.route("/pizzas/reportes", methods=["GET"])
def reportes():
    create_form = forms.ReporteForm(request.form)
    return render_template(
        "pizzas/pedidos.html",
        ventas=[],
        total_acumulado=0,
        tipo_consulta="",
        valor_consulta="",
        form=create_form
    )


@pizzas.route("/pizzas/reportes/dia", methods=["POST"])
def reporte_dia():
    create_form = forms.ReporteForm(request.form)
    dia_semana = create_form.dia_semana.data
    numero_dia = obtener_numero_dia(dia_semana)

    if numero_dia is None:
        flash("Debes seleccionar un día válido.", "danger")
        return redirect(url_for("pizzas.reportes"))

    pedidos = Pedido.query.order_by(Pedido.fecha.asc()).all()

    ventas = [p for p in pedidos if p.fecha.weekday() == numero_dia]
    total_acumulado = sum(v.total for v in ventas)

    return render_template(
        "pizzas/pedidos.html",
        ventas=ventas,
        total_acumulado=total_acumulado,
        tipo_consulta="dia",
        valor_consulta=dia_semana,
        form=create_form
    )


@pizzas.route("/pizzas/reportes/mes", methods=["POST"])
def reporte_mes():
    create_form = forms.ReporteForm(request.form)
    nombre_mes = create_form.mes_nombre.data
    numero_mes = obtener_numero_mes(nombre_mes)

    if numero_mes is None:
        flash("Debes seleccionar un mes válido.", "danger")
        return redirect(url_for("pizzas.reportes"))

    pedidos = Pedido.query.order_by(Pedido.fecha.asc()).all()

    ventas = [p for p in pedidos if p.fecha.month == numero_mes]
    total_acumulado = sum(v.total for v in ventas)

    return render_template(
        "pizzas/pedidos.html",
        ventas=ventas,
        total_acumulado=total_acumulado,
        tipo_consulta="mes",
        valor_consulta=nombre_mes,
        form=create_form
    )