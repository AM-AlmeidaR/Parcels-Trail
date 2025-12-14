from django.db import models

class Entregado(models.Model):
    etiqueta = models.ImageField(upload_to="etiquetas")
    firma = models.ImageField(upload_to="firmas")
    comentarios_recepcion = models.TextField()
    comentarios_entrega = models.TextField(blank=True, null=True)
    receptor = models.CharField(max_length=200)
    fecha_recepcion = models.DateTimeField(auto_now_add=True)
    fecha_entrega = models.DateTimeField(blank=True, null=True)
    empresa = models.CharField(max_length=50, choices=[
        ('DHL', 'DHL'),
        ('FedEx', 'FedEx'),
        ('UPS', 'UPS'),
        ('Correos', 'Correos'),
        ('MRW', 'MRW'),
        ('SEUR', 'SEUR'),
        ('GLS', 'GLS'),
        ('TNT', 'TNT'),
        ('CTT', 'CTT'),
        ('OnTime', 'OnTime'),
        ('NACEX', 'NACEX'),
        ('Paack', 'Paack'),
        ('Tipsa', 'Tipsa'),
        ('Dashcer', 'Dashcer'),
        ('Marina Cargo', 'Marina Cargo'),
        ('Envialia', 'Envialia'),
        ('Tourline', 'Tourline'),
        ('Correos Express', 'Correos Express'),
        ('Zeleris', 'Zeleris'),
        ('ASM', 'ASM'),
        ('Celeritas', 'Celeritas'),
    ], default='')

    def __str__(self):
        return f"Paquete {self.id} - {self.receptor}"

