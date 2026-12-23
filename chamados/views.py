from rest_framework.exceptions import PermissionDenied
from rest_framework.generics import ListAPIView, RetrieveAPIView, get_object_or_404
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.contexto import escrita
from configuracao.api import Paginacao, parametros_paginados
from contas.models import Cidadao
from contas.servicos import perfil_de

from .abertura import abrir_chamado
from .atendimento import alterar_status, registrar_etapa
from .catalogo import salvar_categoria
from .consultas import filtrar_chamados, visiveis_para
from .encaminhamento import categorias_disponiveis
from .models import Acompanhamento, Etapa
from .serializers import (
    AberturaEntrada,
    AberturaSaida,
    CategoriaSaida,
    DetalheChamado,
    EtapaEntrada,
    EtapaSaida,
    FiltrosChamado,
    ResumoChamado,
    StatusEntrada,
)


class Categorias(ListAPIView):
    @escrita
    def post(self, request):
        return salvar_categoria(request)

    serializer_class = CategoriaSaida
    pagination_class = Paginacao

    def get_queryset(self):
        perfil = perfil_de(self.request.user)
        if not isinstance(perfil, Cidadao):
            raise PermissionDenied("Apenas cidadãos consultam as opções de abertura.")
        return categorias_disponiveis(perfil.prefeitura_id)


class Chamados(ListAPIView):
    serializer_class = ResumoChamado
    pagination_class = Paginacao

    def get_queryset(self):
        filtros = parametros_paginados(self.request, FiltrosChamado)
        return (
            filtrar_chamados(self.request.user, filtros)
            .select_related("categoria")
            .defer("descricao")
            .order_by("-criado_em", "-id")
        )

    def post(self, request):
        entrada = AberturaEntrada(data=request.data)
        entrada.is_valid(raise_exception=True)
        chamado = abrir_chamado(request.user, **entrada.validated_data)
        return Response(AberturaSaida(chamado).data, status=201)


class Detalhe(RetrieveAPIView):
    serializer_class = DetalheChamado

    def get_queryset(self):
        return visiveis_para(self.request.user).select_related("categoria", "localizacao")

    def get_object(self):
        return get_object_or_404(self.get_queryset(), pk=self.kwargs["pk"])


class Etapas(ListAPIView):
    serializer_class = EtapaSaida
    pagination_class = Paginacao

    def get_queryset(self):
        chamado = get_object_or_404(visiveis_para(self.request.user), pk=self.kwargs["pk"])
        return chamado.etapas.select_related("autor").only(
            "id", "chamado_id", "descricao", "criado_em", "autor__nome"
        )

    def post(self, request, pk):
        entrada = EtapaEntrada(data=request.data)
        entrada.is_valid(raise_exception=True)
        etapa = registrar_etapa(request.user, pk, **entrada.validated_data)
        return Response(EtapaSaida(etapa).data, status=201)


class DetalheEtapa(RetrieveAPIView):
    serializer_class = EtapaSaida

    def get_queryset(self):
        return (
            Etapa.objects.filter(chamado__in=visiveis_para(self.request.user))
            .select_related("autor")
            .only("id", "descricao", "criado_em", "autor__nome")
        )


class Status(APIView):
    def patch(self, request, pk):
        entrada = StatusEntrada(data=request.data)
        entrada.is_valid(raise_exception=True)
        chamado = alterar_status(request.user, pk, **entrada.validated_data)
        return Response(AberturaSaida(chamado).data)


class Seguir(APIView):
    @escrita
    def definir(self, request, pk, ativo):
        if not isinstance(perfil_de(request.user), Cidadao):
            raise PermissionDenied("Apenas cidadãos podem acompanhar chamados.")
        chamado = get_object_or_404(
            visiveis_para(request.user).select_for_update(of=("self",)), pk=pk, publico=True
        )
        chave = {"cidadao_id": request.user.pk, "chamado": chamado}
        if ativo:
            vinculo, _ = Acompanhamento.objects.get_or_create(**chave)
            if not vinculo.ativo:
                vinculo.ativo = True
                vinculo.save(update_fields=["ativo"])
        else:
            Acompanhamento.objects.filter(**chave, ativo=True).update(ativo=False)
        return Response(status=204)

    def put(self, request, pk):
        return self.definir(request, pk, True)

    def delete(self, request, pk):
        return self.definir(request, pk, False)
