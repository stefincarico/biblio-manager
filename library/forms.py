# library/forms.py

from django import forms
from .models import Prestito, Autore, Libro


class PrestitoForm(forms.ModelForm):
    class Meta:
        # 1. A quale modello è collegato questo form?
        model = Prestito
        
        # 2. Quali campi del modello vogliamo mostrare nel form?
        # Escludiamo l'utente (lo imposteremo automaticamente) e la data di restituzione effettiva.
        fields = ['libro', 'data_restituzione_prevista']
        
        # 3. (Opzionale) Possiamo personalizzare i widget, ad esempio per avere un calendario
        widgets = {
            'data_restituzione_prevista': forms.DateInput(attrs={'type': 'date'}),
        }


class AutoreForm(forms.ModelForm):
    class Meta:
        model = Autore
        fields = ['nome', 'cognome', 'data_di_nascita']
        
        # Possiamo anche personalizzare i widget per gli autori, se necessario
        widgets = {
            'nome': forms.TextInput(attrs={'placeholder': 'Nome dell\'autore'}),
            'cognome': forms.TextInput(attrs={'placeholder': 'Cognome dell\'autore'}),
            'data_di_nascita': forms.DateInput(attrs={'type': 'date'}),
        }

class LibroForm(forms.ModelForm):
    class Meta:
        model = Libro
        fields = ['titolo', 'autori', 'data_pubblicazione', 'sommario']
        widgets = {
            'data_pubblicazione': forms.DateInput(attrs={'type': 'date'}),
            # Rendiamo il campo autori più user-friendly con un widget specifico
            'autori': forms.SelectMultiple(attrs={'size': '5'}),
            'sommario': forms.Textarea(attrs={'rows': 4}),
        }

