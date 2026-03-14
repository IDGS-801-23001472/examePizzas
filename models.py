from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Clientes(db.Model):
    __tablename__ = "clientes"
    id = db.Column(db.Integer, primary_key = True)
    nombre = db.Column(db.String(100), nullable=False)
    direccion = db.Column(db.String(200), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)

    pedidos = db.relationship('Pedido', back_populates="cliente")


class Pizza(db.Model):
    __tablename__ = "pizzas"

    id = db.Column(db.Integer, primary_key=True)
    tamano = db.Column(db.String(20), nullable=False)
    ingredientes = db.Column(db.String(200), nullable=True)
    precio = db.Column(db.Float, nullable=False)

    detalles = db.relationship('DetallesPedido', back_populates="pizza")


class Pedido(db.Model):
    __tablename__ = 'pedidos'

    id = db.Column(db.Integer, primary_key=True)

    id_cliente = db.Column(
            db.Integer, 
            db.ForeignKey('clientes.id'), 
            nullable=False
        )

    fecha = db.Column(db.Date, nullable=False)
    total = db.Column(db.Float, nullable=False, default=0.0)

    cliente = db.relationship(
        'Clientes',
        back_populates='pedidos'
    )

    detalles = db.relationship(
        'DetallesPedido',
        back_populates="pedido"
    )


class DetallesPedido(db.Model):
    __tablename__ = 'detalle_pedido'

    id = db.Column(db.Integer, primary_key=True)

    id_pedido = db.Column(
            db.Integer, 
            db.ForeignKey('pedidos.id'), 
            nullable=False
        )

    id_pizza = db.Column(
            db.Integer,
            db.ForeignKey('pizzas.id'), 
            nullable=False
        )
    
    cantidad = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)

    pedido = db.relationship(
        'Pedido',
        back_populates = 'detalles'
    )

    pizza = db.relationship(
        'Pizza',
        back_populates = 'detalles'
    )


class DetalleTemporal(db.Model):
    __tablename__ = "detalle_temporal"

    id = db.Column(db.Integer, primary_key=True)
    tamano = db.Column(db.String(20), nullable=False)
    ingredientes = db.Column(db.String(200), nullable=True)
    cantidad = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)