# tarefas/forms.py
from django import forms
from .models import Demanda

class DemandaForm(forms.ModelForm):
    class Meta:
        model = Demanda
        # Campos que aparecerão no formulário
        fields = ['titulo', 'responsavel', 'descricao', 'grau_urgencia']

class RespostaDemandaForm(forms.ModelForm):
    class Meta:
        model = Demanda
        # O único campo que este formulário vai mostrar é a 'resposta'
        fields = ['resposta']
        widgets = {
            'resposta': forms.Textarea(attrs={'rows': 5}),
        }