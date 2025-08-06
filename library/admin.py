# library/admin.py

from django.contrib import admin
from .models import Autore, Libro, Prestito


@admin.register(Autore)
class AutoreAdmin(admin.ModelAdmin):
    # Nella lista degli autori, mostriamo nome, cognome e data di nascita.
    list_display = ('cognome', 'nome', 'data_di_nascita')

    # Aggiungiamo una barra di ricerca che cercherà nel nome e nel cognome.
    search_fields = ('nome', 'cognome')


@admin.register(Libro)
class LibroAdmin(admin.ModelAdmin):
    # Nella lista dei libri, mostriamo il titolo e la data di pubblicazione.
    # Non possiamo mettere 'autori' direttamente perché è una relazione ManyToMany.
    # Creeremo una funzione apposita per questo!
    list_display = ('titolo', 'display_autori', 'data_pubblicazione')

    # Aggiungiamo un filtro sulla destra per la data di pubblicazione.
    list_filter = ('data_pubblicazione',)  # La virgola è importante per le tuple con un solo elemento!

    # La barra di ricerca cercherà nel titolo e nel sommario.
    search_fields = ('titolo', 'sommario')

    # Django non sa come mostrare un campo ManyToMany in list_display.
    # Dobbiamo dirglielo noi creando una funzione.
    def display_autori(self, obj):
        # Prende tutti gli autori collegati all'oggetto Libro (obj)
        # e li unisce in una singola stringa, separati da una virgola.
        return ", ".join([autore.nome + " " + autore.cognome for autore in obj.autori.all()])

    # Diamo un'intestazione alla colonna generata dalla nostra funzione.
    display_autori.short_description = 'Autori'


@admin.register(Prestito)
class PrestitoAdmin(admin.ModelAdmin):
    list_display = ('get_libro_titolo', 'utente', 'data_prestito', 'data_restituzione_prevista')
    def get_libro_titolo(self, obj):
        return obj.libro.titolo
    get_libro_titolo.short_description = 'Libro'
