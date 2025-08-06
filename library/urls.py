from django.urls import path
from .views import (
    # Viste relative agli Autori
    AutoreListView,
    AutoreCreateView,
    AutoreUpdateView,
    AutoreDeleteView,
    
    # Viste relative ai Libri
    BookListView,
    BookDetailView,
    LibroCreateView,
    LibroDeleteView,
    LibroUpdateView,
    PrestitoDetailView,
    PrestitoListView,
    
    # Altre viste
    crea_prestito,
    esporta_libri_csv,
    genera_ricevuta_pdf,
    registra_restituzione
)

urlpatterns = [
    # URL PRINCIPALI
    path('', BookListView.as_view(), name='book-list'),
    
    # GESTIONE LIBRI
    path('libro/nuovo/', LibroCreateView.as_view(), name='libro-create'),
    path('libro/<int:pk>/', BookDetailView.as_view(), name='book-detail'),
    path('libro/<int:pk>/modifica/', LibroUpdateView.as_view(), name='libro-update'),
    path('libro/<int:pk>/elimina/', LibroDeleteView.as_view(), name='libro-delete'),
    path('libri/esporta/csv/', esporta_libri_csv, name='esporta-libri-csv'),
    
    # GESTIONE AUTORI
    path('autori/', AutoreListView.as_view(), name='autore-list'),
    path('autore/nuovo/', AutoreCreateView.as_view(), name='autore-create'),
    path('autore/<int:pk>/modifica/', AutoreUpdateView.as_view(), name='autore-update'),
    path('autore/<int:pk>/elimina/', AutoreDeleteView.as_view(), name='autore-delete'),
    
    # PRESTITI
    path('prestiti/', PrestitoListView.as_view(), name='prestito-list'),
    path('prestito/nuovo/', crea_prestito, name='crea-prestito'),
    path('prestito/<int:pk>/', PrestitoDetailView.as_view(), name='prestito-detail'),
    path('prestito/<int:pk>/pdf/', genera_ricevuta_pdf, name='genera-ricevuta-pdf'),
    path('prestito/<int:pk>/restituisci/', registra_restituzione, name='registra-restituzione'), 
]