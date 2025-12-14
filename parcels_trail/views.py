from django.shortcuts import render, get_object_or_404, redirect
from .models import Entregado
from django.utils import timezone
from django.db.models import Q

def recepcion(request):
    paquetes = Entregado.objects.filter(fecha_entrega__isnull=True).order_by('-fecha_recepcion')
    if request.method == "POST":
        etiqueta = request.FILES.get('etiqueta')
        comentarios_recepcion = request.POST.get('comentarios_recepcion')
        empresa = request.POST.get('empresa')
        if etiqueta and comentarios_recepcion and empresa:
            Entregado.objects.create(
                etiqueta=etiqueta,
                comentarios_recepcion=comentarios_recepcion,
                empresa=empresa
            )
            return redirect('recepcion')
        
    # Filtros
    q = request.GET.get('q')
    empresa_filter = request.GET.get('empresa')
    desde = request.GET.get('desde')
    hasta = request.GET.get('hasta')
    if q:
        paquetes = paquetes.filter(comentarios_recepcion__icontains=q)
    if empresa_filter:
        paquetes = paquetes.filter(empresa__icontains=empresa_filter)
    if desde:
        paquetes = paquetes.filter(fecha_recepcion__date__gte=desde)
    if hasta:
        paquetes = paquetes.filter(fecha_recepcion__date__lte=hasta)
    return render(request, "recepcion.html", {"paquetes": paquetes})

def entrega(request, pk):
    paquete = get_object_or_404(Entregado, pk=pk)
    if request.method == "POST":
        paquete.fecha_entrega = timezone.now()
        paquete.comentarios_entrega = request.POST.get("comentarios_entrega", "")
        paquete.receptor = request.POST.get("receptor", "")
        firma = request.FILES.get('firma')
        if firma:
            paquete.firma = firma
        paquete.save()
        return redirect("entregados")
    return render(request, "entregar.html", {"paquete": paquete})

def entregados(request):
    paquetes = Entregado.objects.filter(fecha_entrega__isnull=False).order_by('-fecha_recepcion')
    # filtros por fecha/comentarios
    q = request.GET.get("q")
    empresa = request.GET.get("empresa")
    desde = request.GET.get("desde")
    hasta = request.GET.get("hasta")
    if q:
        paquetes = paquetes.filter(Q(comentarios_entrega__icontains=q) | Q(comentarios_recepcion__icontains=q))
    if empresa:
        paquetes = paquetes.filter(empresa=empresa)
    if desde:
        paquetes = paquetes.filter(fecha_entrega__date__gte=desde)
    if hasta:
        paquetes = paquetes.filter(fecha_entrega__date__lte=hasta)
    empresas_disponibles = Entregado.objects.filter(fecha_entrega__isnull=False).values_list('empresa', flat=True).distinct()
    return render(request, "entregados.html", {"paquetes": paquetes, "empresas": empresas_disponibles})

def detalle(request, pk):
    paquete = get_object_or_404(Entregado, pk=pk)
    return render(request, "detalle.html", {"paquete": paquete})

def home(request):
    return render(request, 'base.html')

def entregar_multi(request):
    if request.method == 'POST':
        paquetes_ids = request.POST.getlist('paquetes')
        if paquetes_ids:
            request.session['paquetes_a_entregar'] = paquetes_ids
            return redirect('entregar_multi_form')
    return redirect('recepcion')

def entregar_multi_form(request):
    paquetes_ids = request.session.get('paquetes_a_entregar', [])
    paquetes = Entregado.objects.filter(id__in=paquetes_ids, fecha_entrega__isnull=True)
    if request.method == 'POST':
        firma = request.FILES.get('firma')
        comentarios_entrega = request.POST.get('comentarios_entrega')
        receptor = request.POST.get('receptor')
        if firma:
            for paquete in paquetes:
                paquete.firma = firma
                paquete.comentarios_entrega = comentarios_entrega
                paquete.receptor = receptor
                paquete.fecha_entrega = timezone.now()
                paquete.save()
            del request.session['paquetes_a_entregar']
            return redirect('entregados')
    return render(request, 'entregar_multi.html', {'paquetes': paquetes})

