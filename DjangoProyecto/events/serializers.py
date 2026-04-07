from rest_framework import serializers#Para transformardatos usando Django
from .models import Evento, ConfiguracionEvento, Servicio#Importar tablas


class ConfiguracionEventoSerializer(serializers.ModelSerializer):
    class Meta:

        model = ConfiguracionEvento #indica a que modelo de BD esta vinculado
        exclude = ("evento",)


class EventoSerializer(serializers.ModelSerializer):
    configuracion = ConfiguracionEventoSerializer(required=False)#required False es para crear un evento sin enviarlo t0do de una o eso tengo entendido por lo que he mirado en internet

    servicios = serializers.PrimaryKeyRelatedField(
        many=True, #Permite recibir la lista de Ids de servicios
        queryset=Servicio.objects.all(), #Para indicar donde tiene que buscar
        required=False
    )

    class Meta:
        model = Evento
        fields = (
            "id",
            "organizador",
            "nombre",
            "tipo",
            "ubicacion",
            "fecha",
            "asistentes_max",
            "servicios",
            "configuracion",
            "creado_en",
            "actualizado_en",
        )
        read_only_fields = ("id", "organizador", "creado_en", "actualizado_en")

    def create(self, validated_data):
        config_data = validated_data.pop("configuracion", None)
        servicios = validated_data.pop("servicios", [])
        #pops los he usado para extrar los datos ns si se podrian extraer con algo que sea mejor

        request = self.context["request"]
        #Crea el evento principal
        evento = Evento.objects.create(organizador=request.user, **validated_data)

        if servicios:
            evento.servicios.set(servicios)#para meter las listas de ids del usuario en el evento

        if config_data:# Lo mismo que antes pero no con ids sino con datos de configuracion que haya ehechioo el usuario
            ConfiguracionEvento.objects.create(evento=evento, **config_data)
        else:
            ConfiguracionEvento.objects.create(evento=evento)#he metido el else por si no envia nada(recomendacion de python para ahorrarme ese error supongo, a mi se me habia olvidado)

        return evento

    def update(self, instance, validated_data):
        #Datos anidados de configuracion y servicio
        config_data = validated_data.pop("configuracion", None)
        servicios = validated_data.pop("servicios", None)

        #Este bloque es para actualizar datos, servicios y configuraciones.
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if servicios is not None:
            instance.servicios.set(servicios)
        if config_data is not None:
            cfg, _ = ConfiguracionEvento.objects.get_or_create(evento=instance)
            for attr, value in config_data.items():
                setattr(cfg, attr, value)
            cfg.save()

        return instance


class EventoCloneSerializer(serializers.Serializer):
    nombre = serializers.CharField(required=False, allow_blank=True)
    fecha = serializers.DateField(required=False)
    asistentes_max = serializers.IntegerField(required=False, min_value=0)#Para evitar asistentes negativos que seria un sin sentido
    ubicacion = serializers.IntegerField(required=False)
    tipo = serializers.IntegerField(required=False)