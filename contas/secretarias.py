from rest_framework import serializers
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.generics import ListAPIView, RetrieveAPIView
from rest_framework.response import Response

from auditoria.contexto import escrita
from chamados.encaminhamento import vinculo_local
from configuracao.api import Identificador, Paginacao

from .gestao import DadosOrgao, EdicaoOrgao, OrgaoSaida, editar_conta, gravar
from .models import Administrador, Prefeitura, Secretaria
from .servicos import criar_conta, perfil_de, prefeitura_ativa


class NovaSecretaria(DadosOrgao):
    prefeitura_id = Identificador(required=False)


class SecretariaSaida(OrgaoSaida):
    prefeitura_id = serializers.IntegerField()


class Gestao:
    serializer_class = SecretariaSaida

    def cidade(self):
        perfil = perfil_de(self.request.user)
        if isinstance(perfil, Prefeitura):
            return perfil.pk
        if not isinstance(perfil, Administrador):
            raise PermissionDenied("Gestão restrita à prefeitura e ao administrador.")
        return None

    def get_queryset(self):
        cidade = self.cidade()
        consulta = Secretaria.objects.select_related("usuario").order_by("usuario__nome", "pk")
        return consulta.filter(prefeitura_id=cidade) if cidade else consulta


class Secretarias(Gestao, ListAPIView):
    pagination_class = Paginacao

    @escrita
    def post(self, request):
        cidade = self.cidade()
        entrada = NovaSecretaria(data=request.data)
        entrada.is_valid(raise_exception=True)
        dados = entrada.validated_data
        destino = dados.pop("prefeitura_id", cidade)
        if not destino or (cidade and destino != cidade):
            raise ValidationError({"prefeitura_id": "Informe uma prefeitura autorizada."})
        secretaria = gravar(
            lambda: criar_conta(Secretaria, prefeitura=prefeitura_ativa(destino), **dados)
        )
        return Response(self.get_serializer(secretaria).data, status=201)


class DetalheSecretaria(Gestao, RetrieveAPIView):
    @escrita
    def patch(self, request, pk):
        def alterar():
            cidade = prefeitura_ativa(self.get_object().prefeitura_id)
            secretaria = self.get_queryset().select_for_update().get(pk=pk)
            entrada = EdicaoOrgao(data=request.data)
            entrada.is_valid(raise_exception=True)
            dados = entrada.validated_data
            if dados.get("is_active") and not secretaria.usuario.is_active:
                for categoria in secretaria.coberturas.values_list("categoria_id", flat=True):
                    vinculo_local(cidade.pk, categoria)
            editar_conta(secretaria, dados)
            lacunas = []
            if not secretaria.usuario.is_active:
                lacunas = list(
                    secretaria.coberturas.filter(categoria__ativo=True)
                    .order_by("categoria__nome")
                    .values_list("categoria__nome", flat=True)
                )
            return self.get_serializer(secretaria).data | {"categorias_sem_cobertura": lacunas}

        return Response(gravar(alterar))
