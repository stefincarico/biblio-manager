# library/views.py

# Standard Library
import csv

# Django Core
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView
)

from django.template.loader import render_to_string
from weasyprint import HTML

# Modelli locali
from .models import Autore, Libro, Prestito

# Form locali
from .forms import AutoreForm, LibroForm, PrestitoForm



class BookListView(LoginRequiredMixin,ListView):
    # 1. Quale modello vogliamo usare?
    model = Libro

    # 2. Come vogliamo chiamare la lista di oggetti nel template?
    context_object_name = 'elenco_libri'

    # 3. Quale template deve essere usato per mostrare la pagina?
    template_name = 'library/book_list.html'
    login_url = '/accounts/login/'

        # NUOVO METODO
    def get_queryset(self):
        # Prendiamo il queryset di base (tutti i libri)
        queryset = super().get_queryset()
        
        # Prendiamo il parametro 'q' dall'URL (se esiste)
        query = self.request.GET.get('q')
        
        # Se l'utente ha effettivamente cercato qualcosa...
        if query:
            # ... filtriamo il queryset!
            # Cerchiamo nei titoli E nei cognomi degli autori.
            # distinct() è importante per evitare duplicati se un libro matcha
            # sia per titolo che per autore.
            queryset = queryset.filter(
                Q(titolo__icontains=query) |
                Q(autori__cognome__icontains=query) |
                Q(autori__nome__icontains=query)
            ).distinct()
            
        return queryset


class BookDetailView(DetailView):
    # 1. Quale modello vogliamo usare?
    model = Libro

    # 2. Come vogliamo chiamare l'oggetto nel template?
    context_object_name = 'libro'

    # 3. Quale template deve essere usato per mostrare la pagina?
    template_name = 'library/book_detail.html'


# VISTA PER CREARE UN NUOVO AUTORE
class AutoreCreateView(LoginRequiredMixin, CreateView):
    model = Autore
    form_class = AutoreForm
    template_name = 'library/autore_form.html'
    # Dopo la creazione, reindirizza alla lista degli autori (che non abbiamo ancora, ma creeremo)
    # Per ora, reindirizziamo alla homepage.
    success_url = reverse_lazy('autore-list')


# VISTA PER MODIFICARE UN AUTORE ESISTENTE
class AutoreUpdateView(LoginRequiredMixin, UpdateView):
    model = Autore
    form_class = AutoreForm
    template_name = 'library/autore_form.html'
    success_url = reverse_lazy('autore-list')


# VISTA PER ELIMINARE UN AUTORE
class AutoreDeleteView(LoginRequiredMixin, DeleteView):
    model = Autore
    template_name = 'library/autore_confirm_delete.html'
    success_url = reverse_lazy('autore-list')

class AutoreListView(LoginRequiredMixin, ListView):
    model = Autore
    context_object_name = 'elenco_autori'
    template_name = 'library/autore_list.html'
    login_url = '/accounts/login/'

# NUOVA VISTA PER ESPORTARE I LIBRI IN CSV
@login_required
def esporta_libri_csv(request):
    # 1. Crea l'oggetto HttpResponse con gli header CSV corretti.
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="elenco_libri.csv"'

    # 2. Crea un "writer" CSV che scriverà nella nostra response.
    writer = csv.writer(response)
    
    # 3. Scrivi la riga di intestazione del file.
    writer.writerow(['Titolo', 'Autori', 'Data Pubblicazione', 'Sommario'])
    
    # 4. Recupera tutti i libri dal database.
    libri = Libro.objects.all()
    
    # 5. Scrivi una riga per ogni libro.
    for libro in libri:
        # Gestiamo gli autori (relazione ManyToMany)
        autori = ", ".join([f"{a.nome} {a.cognome}" for a in libro.autori.all()])
        writer.writerow([libro.titolo, autori, libro.data_pubblicazione, libro.sommario])
        
    # 6. Restituisci la response modificata.
    return response


# VISTE PER LA GESTIONE DEI LIBRI
class LibroCreateView(LoginRequiredMixin, CreateView):
    model = Libro
    form_class = LibroForm
    template_name = 'library/libro_form.html'
    success_url = reverse_lazy('book-list')

class LibroUpdateView(LoginRequiredMixin, UpdateView):
    model = Libro
    form_class = LibroForm
    template_name = 'library/libro_form.html'
    # Dopo la modifica, reindirizza alla pagina di dettaglio del libro stesso
    def get_success_url(self):
        return reverse_lazy('book-detail', kwargs={'pk': self.object.pk})

class LibroDeleteView(LoginRequiredMixin, DeleteView):
    model = Libro
    template_name = 'library/libro_confirm_delete.html'
    success_url = reverse_lazy('book-list')


# NUOVA VISTA PER CREARE UN PRESTITO
@login_required # Questo decoratore protegge la vista
def crea_prestito(request):
    # Se il form viene inviato (metodo POST)
    if request.method == 'POST':
        # Crea un'istanza del form con i dati inviati
        form = PrestitoForm(request.POST)
        # Se il form è valido (tutti i dati sono corretti)
        if form.is_valid():
            # Non salvare subito! Dobbiamo prima aggiungere l'utente.
            prestito = form.save(commit=False)
            # Imposta l'utente del prestito all'utente attualmente loggato
            prestito.utente = request.user
            # Ora possiamo salvare l'oggetto completo nel database
            prestito.save()
            # Reindirizza l'utente alla pagina di dettaglio del libro prestato
            return redirect('prestito-list')
    # Se la pagina viene solo visitata (metodo GET)
    else:
        # Crea un'istanza vuota del form
        form = PrestitoForm()
        
    # Rendi il template, passandogli il form (vuoto o con errori)
    return render(request, 'library/prestito_form.html', {'form': form})


# VISTA PER GENERARE LA RICEVUTA PDF
@login_required
def genera_ricevuta_pdf(request, pk):
    # 1. Recupera l'oggetto Prestito
    try:
        prestito = Prestito.objects.get(pk=pk)
    except Prestito.DoesNotExist:
        return HttpResponse("Prestito non trovato.", status=404)

    # 2. Renderizza il template HTML in una stringa
    context = {'prestito': prestito}
    html_string = render_to_string('library/ricevuta_prestito_pdf.html', context)
    
    # 3. Crea il PDF con WeasyPrint
    html = HTML(string=html_string)
    pdf_file = html.write_pdf()

    # 4. Crea la risposta HTTP
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="ricevuta_prestito_{prestito.id}.pdf"'
    
    return response


class PrestitoDetailView(LoginRequiredMixin, DetailView):
    model = Prestito
    template_name = 'library/prestito_detail.html'
    context_object_name = 'prestito'

# NUOVA VISTA PER LA LISTA DEI PRESTITI
class PrestitoListView(LoginRequiredMixin, ListView):
    model = Prestito
    context_object_name = 'elenco_prestiti'
    template_name = 'library/prestito_list.html'
    login_url = '/accounts/login/'
    
    # Ordiniamo i prestiti per data, dal più recente al più vecchio
    ordering = ['-data_prestito']


# NUOVA VISTA PER REGISTRARE LA RESTITUZIONE
@login_required
@require_POST # Questa vista accetta solo richieste POST per sicurezza
def registra_restituzione(request, pk):
    prestito = Prestito.objects.get(pk=pk)
    # Impostiamo la data di restituzione effettiva a "ora"
    prestito.data_restituzione_effettiva = timezone.now().date()
    prestito.save()
    # Reindirizziamo l'utente alla lista dei prestiti
    return redirect('prestito-list')