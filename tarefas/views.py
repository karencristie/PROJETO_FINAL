# tarefas/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import DemandaForm, RespostaDemandaForm
from .models import Demanda
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.views.decorators.http import require_POST

# Função para checar se o usuário é Administrador (staff)
def is_admin(user):
    return user.is_staff

@login_required
def cadastrar_demanda(request):
    if request.method == 'POST':
        form = DemandaForm(request.POST)
        if form.is_valid():
            demanda = form.save(commit=False)
            demanda.solicitante = request.user # Associa o usuário logado
            demanda.save()
            return redirect('pagina_sucesso') # Redireciona para uma página de sucesso
    else:
        form = DemandaForm()
    
    return render(request, 'tarefas/cadastrar_demanda.html', {'form': form})

@login_required
@user_passes_test(is_admin) # Apenas usuários marcados como 'staff' podem acessar
def lista_restrita(request):
    # Busca todas as demandas, ordenadas pela data de criação mais recente
    todas_demandas = Demanda.objects.all().order_by('-data_criacao')
    return render(request, 'tarefas/lista_restrita.html', {'demandas': todas_demandas})

# Uma view simples para a página de sucesso
def pagina_sucesso(request):
    return render(request, 'tarefas/sucesso.html')

def registrar_usuario(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            form.save() # Salva o usuário
            
            # ESTA LINHA É ESSENCIAL E DEVE ESTAR AQUI DENTRO
            return redirect('registro_sucesso') 
            
    else:
        form = UserCreationForm()
    
    # Se o form NÃO for POST ou NÃO for válido, ele vem para cá:
    return render(request, 'tarefas/registrar.html', {'form': form})

@login_required # Garante que o usuário esteja logado
def minhas_demandas(request):
    # Filtra as demandas para pegar apenas aquelas onde o 'solicitante' é o usuário logado
    demandas_do_usuario = Demanda.objects.filter(solicitante=request.user).order_by('-data_criacao')
    return render(request, 'tarefas/minhas_demandas.html', {'demandas': demandas_do_usuario})



@require_POST # Garante que esta view só aceite requisições POST
@login_required
@user_passes_test(is_admin)
def marcar_em_andamento(request, demanda_id):
    demanda = get_object_or_404(Demanda, id=demanda_id)
    demanda.status = 'AND'
    demanda.save()
    return redirect('lista_restrita')

@require_POST
@login_required
@user_passes_test(is_admin)
def marcar_concluida(request, demanda_id):
    demanda = get_object_or_404(Demanda, id=demanda_id)
    demanda.status = 'CON'
    demanda.save()
    return redirect('lista_restrita')

@require_POST
@login_required
@user_passes_test(is_admin)
def excluir_demanda(request, demanda_id):
    demanda = get_object_or_404(Demanda, id=demanda_id)
    demanda.delete()
    return redirect('lista_restrita')

def registro_sucesso(request):
    return render(request, 'tarefas/registro_sucesso.html')

@login_required
@user_passes_test(is_admin)
def responder_demanda(request, demanda_id):
    demanda = get_object_or_404(Demanda, id=demanda_id)

    if request.method == 'POST':
        form = RespostaDemandaForm(request.POST, instance=demanda)
        if form.is_valid():
            form.save()
            messages.success(request, 'Resposta salva com sucesso!')
            return redirect('lista_restrita')
    else:
        # Preenche o formulário com a resposta existente (se houver)
        form = RespostaDemandaForm(instance=demanda)

    return render(request, 'tarefas/responder_demanda.html', {
        'form': form,
        'demanda': demanda
    })

@login_required
def editar_demanda(request, demanda_id):
    demanda = get_object_or_404(Demanda, id=demanda_id)

    # Verificação de Segurança 1: A demanda é do usuário?
    if demanda.solicitante != request.user:
        messages.error(request, 'Você não tem permissão para editar esta demanda.')
        return redirect('minhas_demandas')

    # Verificação de Segurança 2: A demanda AINDA está pendente?
    if demanda.status != 'PEN':
        messages.error(request, 'Esta demanda já está em andamento e não pode mais ser editada.')
        return redirect('minhas_demandas')

    # Se o método for POST (enviando o formulário editado)
    if request.method == 'POST':
        # Carrega o formulário com os dados novos (request.POST) e os dados antigos (instance=demanda)
        form = DemandaForm(request.POST, instance=demanda)
        if form.is_valid():
            form.save()
            messages.success(request, 'Demanda atualizada com sucesso!')
            return redirect('minhas_demandas')
    
    # Se o método for GET (apenas abrindo a página de edição)
    else:
        # Carrega o formulário com os dados existentes da demanda
        form = DemandaForm(instance=demanda)

    return render(request, 'tarefas/editar_demanda.html', {
        'form': form,
        'demanda': demanda
    })