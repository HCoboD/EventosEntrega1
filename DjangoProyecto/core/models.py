from django.db import models

#Ns si comentar mucho es una buena practica o no pero a mi me ayuda a entenderlo mas rapido cuando llevo dias sin verlo o me cuesta entender el funcionamiento de algo, asi que comento bastante(en Informatica2 me ayuda mucho y estoy aplicandolo en todo)

# Define los parámetros de del sistema (Singleton).
#Esta clase controla: moneda, impuestos, asistentes, notificaciones, estado de mantenimiento y fecha de última actualización.

class GlobalSettings(models.Model):
    moneda = models.CharField(max_length=10, default="EUR")
    impuestos_pct = models.DecimalField(max_digits=5, decimal_places=2, default=21.00)
    max_asistentes = models.PositiveIntegerField(default=500)
    notificaciones = models.BooleanField(default=True)
    mantenimiento = models.BooleanField(default=False)
    actualizado_en = models.DateTimeField(auto_now=True)



    @classmethod
    def load(cls) -> "GlobalSettings":
        obj, _created = cls.objects.get_or_create(pk=1) # Esto lo he creado para que sea un singelton y sea unico( si es la primera vez lo crea y sino lo sustituye)
        return obj


# garantiza que solo sea una siguiendo la estructura singelton como se pide.
    def save(self, *args, **kwargs):
        self.pk = 1
        return super().save(*args, **kwargs)



    def __str__(self) -> str:
        return "Configuración Global (singleton en BD)"
