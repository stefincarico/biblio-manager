from django.db import models
from django.contrib.auth.models import User


# Modello per l'Autore
class Autore(models.Model):
    # Un campo di testo breve per il nome. Max 100 caratteri.
    nome = models.CharField(max_length=100)
    # Un campo di testo breve per il cognome.
    cognome = models.CharField(max_length=100)
    # Data di nascita. Può anche essere vuota (null=True, blank=True).
    data_di_nascita = models.DateField(null=True, blank=True)

    # Questo metodo speciale __str__ definisce come l'oggetto verrà
    # rappresentato come stringa. È utilissimo nell'admin di Django!
    def __str__(self):
        return f"{self.nome} {self.cognome}"

    class Meta:
        verbose_name = "Autore"  # Nome al singolare
        verbose_name_plural = "Autori"  # Nome al plurale
        ordering = ['cognome', 'nome']  # Ordina per cognome e poi per nome


# Modello per il Libro - VERSIONE AGGIORNATA
class Libro(models.Model):
    titolo = models.CharField(max_length=200)

    # --- LA MODIFICA CHIAVE È QUI! ---
    # Usiamo ManyToManyField invece di ForeignKey.
    # Questo ci permette di associare un libro a più autori.
    # Il primo argomento è il modello a cui ci colleghiamo ('Author').
    # 'related_name' funziona come prima.
    autori = models.ManyToManyField(Autore, related_name='libri')

    data_pubblicazione = models.DateField()
    sommario = models.TextField()

    # Anche qui, modifichiamo il metodo __str__ per essere più utile.
    # Sebbene un libro possa avere più autori, per una rappresentazione rapida
    # mostriamo solo il titolo, che è inequivocabile.
    def __str__(self):
        return self.titolo

    class Meta:
        verbose_name = "Libro"  # Nome al singolare
        verbose_name_plural = "Libri"  # Nome al plurale
        ordering = ['titolo']  # Ordina per cognome e poi per nome


# NUOVO MODELLO
class Prestito(models.Model):
    libro = models.ForeignKey(Libro, on_delete=models.CASCADE)
    utente = models.ForeignKey(User, on_delete=models.CASCADE)
    data_prestito = models.DateField(auto_now_add=True)  # Imposta automaticamente la data odierna alla creazione
    data_restituzione_prevista = models.DateField()
    data_restituzione_effettiva = models.DateField(null=True, blank=True)  # Può essere vuoto all'inizio

    def __str__(self):
        return f"'{self.libro.titolo}' prestato a {self.utente.username}"
