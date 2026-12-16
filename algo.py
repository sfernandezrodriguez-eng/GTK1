import sys
import gi
gi.require_version('Gtk', '4.0')
from gi.repository import Gtk, Gio, GObject

class Producto(GObject.Object):
    nome = GObject.Property(type=str)
    categoria = GObject.Property(type=str)
    precio = GObject.Property(type=float)
    cantidad = GObject.Property(type=int)

    def __init__(self, nome, categoria, precio, cantidad):
        super().__init__()
        self.nome = nome
        self.categoria = categoria
        self.precio = precio
        self.cantidad = cantidad


class FiestraPrincipal(Gtk.ApplicationWindow):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.set_title("Principal")
        self.set_default_size(400, 300)

        caixa = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        caixa.set_margin_start(12)
        caixa.set_margin_end(12)
        caixa.set_margin_top(12)
        caixa.set_margin_bottom(12)
        self.set_child(caixa)

        self.search_entry = Gtk.SearchEntry(
            placeholder_text="Filtrar por nombre o categoria..."
        )
        caixa.append(self.search_entry)

        self.modelo = Gio.ListStore(item_type=Producto)
        datos = [
            Producto("Producto 1", "Categoria A", 10.0, 5),
            Producto("Producto 2", "Categoria B", 15.0, 3),
            Producto("Producto 3", "Categoria A", 20.0, 8),
            Producto("Producto 4", "Categoria C", 25.0, 2),
            Producto("Producto 5", "Categoria B", 30.0, 6),
        ]
        for producto in datos:
            self.modelo.append(producto)

        self.filtro = Gtk.CustomFilter.new(self._coincide_busqueda)
        self.modelo_filtrado = Gtk.FilterListModel(
            model=self.modelo,
            filter=self.filtro,
        )
        modelo_seleccion = Gtk.NoSelection(model=self.modelo_filtrado)

        self.vista_columna = Gtk.ColumnView(model=modelo_seleccion)
        self.vista_columna.set_show_column_separators(True)
        self.vista_columna.set_show_row_separators(True)
        self.vista_columna.set_vexpand(True)

        self._engadir_columna_texto("Producto", "nome", True)
        self._engadir_columna_texto("Categoria", "categoria", True)
        self._engadir_columna_texto("Precio", "precio", True)
        self._engadir_columna_texto("Cantidad", "cantidad", True)

        caixa.append(self.vista_columna)
        self.search_entry.connect("search-changed", self._actualizar_filtro)

    def _coincide_busqueda(self, producto):
        texto = self.search_entry.get_text().strip().casefold()
        if not texto:
            return True
        return (
            texto in producto.nome.casefold()
            or texto in producto.categoria.casefold()
        )

    def _actualizar_filtro(self, _entrada):
        self.filtro.changed(Gtk.FilterChange.DIFFERENT)

    def _engadir_columna_texto(self, titulo, propiedad, expandir=False):
        fabrica = Gtk.SignalListItemFactory()
        fabrica.connect("setup", self._preparar_celda)
        fabrica.connect("bind", self._enlazar_celda, propiedad)

        columna = Gtk.ColumnViewColumn(title=titulo, factory=fabrica)
        columna.set_expand(expandir)
        self.vista_columna.append_column(columna)

    @staticmethod
    def _preparar_celda(_fabrica, item):
        item.set_child(Gtk.Label(xalign=0))

    @staticmethod
    def _enlazar_celda(_fabrica, item, propiedad):
        producto = item.get_item()
        etiqueta = item.get_child()
        valor = getattr(producto, propiedad)
        etiqueta.set_text(str(valor))


class MinaAplicacion(Gtk.Application):
    def __init__(self, *args, **kwargs):
        super().__init__(
            *args,
            application_id="es.dam26.Productos",
            **kwargs,
        )
        self.connect("activate", self.on_activate)

    def on_activate(self, _app):
        fiestra = FiestraPrincipal(application=self)
        fiestra.present()


if __name__ == "__main__":
    app = MinaAplicacion()
    app.run(sys.argv)