import datetime
import os
import json
import base64
from django.core.management.base import BaseCommand
from django.conf import settings
from parcels_trail.models import Entregado

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors


class Command(BaseCommand):
    help = "Genera informe mensual de paquetes entregados en PDF y JSON"

    def handle(self, *args, **kwargs):
        hoy = datetime.date.today()
        primer_dia_mes_actual = hoy.replace(day=1)
        ultimo_dia_mes_anterior = primer_dia_mes_actual - \
            datetime.timedelta(days=1)
        primer_dia_mes_anterior = ultimo_dia_mes_anterior.replace(day=1)

        entregados = Entregado.objects.filter(
            fecha_entrega__date__gte=primer_dia_mes_anterior,
            fecha_entrega__date__lte=ultimo_dia_mes_anterior
        )
        if not entregados.exists():
            self.stdout.write(self.style.WARNING(
                "No hay entregados en el mes anterior"))
            return

        export_dir = os.path.join(settings.BASE_DIR, "exports")
        os.makedirs(export_dir, exist_ok=True)

        nombre_pdf = f"informe_entregados_{primer_dia_mes_anterior.strftime('%B_%Y')}.pdf"
        nombre_json = f"informe_entregados_{primer_dia_mes_anterior.strftime('%B_%Y')}.json"

        ruta_pdf = os.path.join(export_dir, nombre_pdf)
        ruta_json = os.path.join(export_dir, nombre_json)

        # PDF

        doc = SimpleDocTemplate(ruta_pdf)
        data = [["Etiqueta", "Firma", "Recepción", "Entrega",
                 "Receptor", "Comentarios recepción", "Comentarios entrega"]]
        for e in entregados:
            data.append([
                os.path.basename(e.etiqueta.name),
                os.path.basename(e.firma.name),
                e.fecha_recepcion.strftime("%Y-%m-%d %H:%M"),
                e.fecha_entrega.strftime("%Y-%m-%d %H:%M"),
                e.receptor,
                e.comentarios_recepcion,
                e.comentarios_entrega
            ])
        table = Table(data)
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 1, colors.black),
        ]))
        doc.build([table])

        # JSON
        registros = []
        for e in entregados:
            with open(e.etiqueta.path, "rb") as img_file:
                etiqueta_b64 = "data:image/jpeg;base64," + base64.b64encode(img_file.read()).decode()
            with open(e.firma.path, "rb") as img_file:
                firma_b64 = "data:image/png;base64," + base64.b64encode(img_file.read()).decode()
            registros.append({
                "id": e.id,
                "etiqueta": etiqueta_b64,
                "firma": firma_b64,
                "comentarios_recepcion": e.comentarios_recepcion,
                "comentarios_entrega": e.comentarios_entrega,
                "receptor": e.receptor,
                "fecha_recepcion": e.fecha_recepcion.isoformat(),
                "fecha_entrega": e.fecha_entrega.isoformat()
            })
        with open(ruta_json, "w", encoding="utf-8") as f:
            json.dump(registros, f, ensure_ascii=False, indent=4)

        # Borrar registros
        entregados.delete()
        self.stdout.write(self.style.SUCCESS(
            f"Informe generado: {ruta_pdf}, {ruta_json}"))

