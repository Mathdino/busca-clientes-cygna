# Ordem de coleta: fase 1 SP capital -> 2 Sudeste -> 3 Sul + Centro-Oeste -> 4 Norte + Nordeste
NICHOS = [
    ("Clínica de estética", "clínica de estética"),
    ("Salão de beleza", "salão de beleza"),
    ("Barbearia", "barbearia"),
    ("Nail designer / esmalteria", "esmalteria nail designer"),
    ("Lash designer", "lash designer extensão de cílios"),
    ("Sobrancelhas / micropigmentação", "design de sobrancelhas micropigmentação"),
    ("Depilação", "estúdio de depilação"),
    ("Spa / massagem", "spa estética corporal massagem"),
]

SP_BAIRROS = ["Moema", "Pinheiros", "Vila Mariana", "Itaim Bibi", "Jardins", "Perdizes", "Santana", "Tatuapé",
    "Mooca", "Lapa", "Butantã", "Brooklin", "Campo Belo", "Vila Olímpia", "Saúde", "Ipiranga", "Santo Amaro",
    "Morumbi", "Vila Madalena", "Consolação", "Bela Vista", "Liberdade", "Penha", "Itaquera", "Vila Prudente",
    "Aricanduva", "Tucuruvi", "Casa Verde", "Freguesia do Ó", "Pirituba", "Vila Leopoldina", "Jabaquara",
    "Campo Limpo", "Capão Redondo", "Grajaú", "Interlagos", "Cidade Ademar", "São Mateus", "Guaianases",
    "Itaim Paulista", "São Miguel Paulista", "Ermelino Matarazzo", "Vila Formosa", "Água Rasa", "Belém",
    "Bom Retiro", "Barra Funda", "Jaguaré", "Rio Pequeno", "Vila Sônia", "Cursino", "Sacomã", "Anália Franco",
    "Vila Guilherme", "Vila Maria", "Jaçanã", "Tremembé", "Limão", "Brasilândia", "Parelheiros", "Cidade Tiradentes"]

def _c(uf, *cidades):
    return [(c, uf) for c in cidades]

SUDESTE = (
    _c("SP", "Guarulhos", "Osasco", "Santo André", "São Bernardo do Campo", "São Caetano do Sul", "Diadema",
       "Mauá", "Mogi das Cruzes", "Suzano", "Itaquaquecetuba", "Barueri", "Carapicuíba", "Taboão da Serra",
       "Cotia", "Santana de Parnaíba", "Campinas", "Santos", "São Vicente", "Praia Grande", "Guarujá",
       "Sorocaba", "Jundiaí", "Ribeirão Preto", "São José dos Campos", "Taubaté", "Jacareí", "Piracicaba",
       "Bauru", "São José do Rio Preto", "Limeira", "Americana", "Indaiatuba", "Franca", "Presidente Prudente",
       "Marília", "Araraquara", "São Carlos", "Atibaia", "Bragança Paulista", "Itu", "Hortolândia", "Sumaré",
       "Valinhos", "Vinhedo", "Paulínia", "Rio Claro", "Araçatuba")
    + [("Rio de Janeiro - " + b, "RJ") for b in ["Barra da Tijuca", "Copacabana", "Tijuca", "Botafogo",
       "Recreio dos Bandeirantes", "Campo Grande", "Méier", "Madureira", "Ipanema", "Leblon", "Jacarepaguá",
       "Ilha do Governador", "Centro"]]
    + _c("RJ", "Niterói", "São Gonçalo", "Duque de Caxias", "Nova Iguaçu", "Petrópolis", "Volta Redonda",
       "Campos dos Goytacazes", "Macaé", "Cabo Frio", "Resende", "Teresópolis", "Itaboraí", "Maricá")
    + [("Belo Horizonte - " + b, "MG") for b in ["Savassi", "Centro", "Pampulha", "Buritis", "Barreiro",
       "Venda Nova", "Funcionários", "Castelo"]]
    + _c("MG", "Contagem", "Betim", "Nova Lima", "Uberlândia", "Juiz de Fora", "Montes Claros", "Uberaba",
       "Governador Valadares", "Ipatinga", "Sete Lagoas", "Divinópolis", "Poços de Caldas", "Varginha",
       "Pouso Alegre", "Patos de Minas", "Lavras")
    + _c("ES", "Vitória", "Vila Velha", "Serra", "Cariacica", "Cachoeiro de Itapemirim", "Linhares", "Guarapari")
)

SUL_CO = (
    [("Curitiba - " + b, "PR") for b in ["Batel", "Centro", "Água Verde", "Portão", "Boqueirão", "Cidade Industrial", "Bigorrilho", "Cabral"]]
    + _c("PR", "Londrina", "Maringá", "Ponta Grossa", "Cascavel", "São José dos Pinhais", "Foz do Iguaçu",
         "Colombo", "Guarapuava", "Toledo", "Apucarana")
    + _c("SC", "Florianópolis", "Joinville", "Blumenau", "São José", "Itajaí", "Balneário Camboriú", "Chapecó",
         "Criciúma", "Palhoça", "Jaraguá do Sul", "Brusque", "Lages")
    + [("Porto Alegre - " + b, "RS") for b in ["Moinhos de Vento", "Centro Histórico", "Menino Deus", "Petrópolis", "Cristal", "Sarandi"]]
    + _c("RS", "Caxias do Sul", "Canoas", "Pelotas", "Santa Maria", "Gravataí", "Novo Hamburgo",
         "São Leopoldo", "Passo Fundo", "Viamão", "Santa Cruz do Sul")
    + [("Brasília - " + b, "DF") for b in ["Asa Sul", "Asa Norte", "Águas Claras", "Taguatinga", "Ceilândia",
       "Sudoeste", "Lago Sul", "Guará", "Samambaia", "Sobradinho"]]
    + [("Goiânia - " + b, "GO") for b in ["Setor Bueno", "Setor Marista", "Setor Oeste", "Centro", "Jardim América"]]
    + _c("GO", "Aparecida de Goiânia", "Anápolis", "Rio Verde", "Catalão")
    + _c("MT", "Cuiabá", "Várzea Grande", "Rondonópolis", "Sinop")
    + _c("MS", "Campo Grande", "Dourados", "Três Lagoas")
)

NORTE_NE = (
    [("Salvador - " + b, "BA") for b in ["Pituba", "Barra", "Itaigara", "Caminho das Árvores", "Imbuí", "Rio Vermelho", "Cabula"]]
    + _c("BA", "Feira de Santana", "Vitória da Conquista", "Camaçari", "Lauro de Freitas", "Ilhéus", "Juazeiro", "Itabuna")
    + [("Recife - " + b, "PE") for b in ["Boa Viagem", "Casa Forte", "Graças", "Espinheiro"]]
    + _c("PE", "Jaboatão dos Guararapes", "Olinda", "Caruaru", "Petrolina", "Paulista")
    + [("Fortaleza - " + b, "CE") for b in ["Aldeota", "Meireles", "Cocó", "Messejana", "Papicu"]]
    + _c("CE", "Caucaia", "Juazeiro do Norte", "Sobral", "Maracanaú")
    + _c("RN", "Natal", "Mossoró", "Parnamirim")
    + _c("PB", "João Pessoa", "Campina Grande")
    + _c("AL", "Maceió", "Arapiraca")
    + _c("SE", "Aracaju")
    + _c("PI", "Teresina", "Parnaíba")
    + _c("MA", "São Luís", "Imperatriz")
    + _c("PA", "Belém", "Ananindeua", "Santarém", "Marabá")
    + [("Manaus - " + b, "AM") for b in ["Adrianópolis", "Ponta Negra", "Centro", "Cidade Nova", "Parque 10 de Novembro"]]
    + _c("RO", "Porto Velho", "Ji-Paraná")
    + _c("TO", "Palmas", "Araguaína")
    + _c("AC", "Rio Branco")
    + _c("AP", "Macapá")
    + _c("RR", "Boa Vista")
)

def locais():
    out = []
    for b in SP_BAIRROS:
        out.append(("1-SP capital", f"{b} São Paulo SP", "São Paulo", "SP", f"{b}, São Paulo, SP, Brasil"))
    for fase, lst in [("2-Sudeste", SUDESTE), ("3-Sul e Centro-Oeste", SUL_CO), ("4-Norte e Nordeste", NORTE_NE)]:
        for nome, uf in lst:
            cidade = nome.split(" - ")[0]
            if " - " in nome:
                cid, bai = nome.split(" - ")
                busca, geo = f"{bai} {cid} {uf}", f"{bai}, {cid}, {uf}, Brasil"
            else:
                busca, geo = f"{nome} {uf}", f"{nome}, {uf}, Brasil"
            out.append((fase, busca, cidade, uf, geo))
    return out
