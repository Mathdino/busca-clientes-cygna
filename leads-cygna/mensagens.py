"""Modelos de primeira mensagem de WhatsApp por segmento (prospecção Cygna).

Para mudar um texto, edite aqui e rode `python -X utf8 planilha.py`: a coluna
Mensagem e o link "Enviar" de todos os leads são refeitos (as marcações de
Status, Data, Canal e Observações continuam preservadas).

Campos que entram em cada texto:
  {nome}    nome do estabelecimento, limpo (sem " - filial", sem CAIXA ALTA)
  {elogio}  elogio às avaliações no Google (sem citar números), só quando nota >= 4,7 e 15+ avaliações
Só cite recurso que o Cygna tem de fato (conferido no site em 20/10/2026):
link de agendamento 24h, lembrete e confirmação por WhatsApp, sinal via Pix,
ficha e anamnese, pacotes de sessões, comissões, estoque, financeiro, 14 dias grátis sem cartão.
"""
import re

OFERTA = 'Dá pra testar 14 dias grátis, sem cartão. Posso te mandar o link pra conhecer?'

# segmento -> (pergunta de abertura, o que o Cygna resolve para esse segmento)
MODELOS = {
    'Barbearia': (
        'Aí na {nome} os horários ainda são marcados no caderninho, na planilha ou só pelo WhatsApp?',
        'Sou da Cygna, um sistema de agendamento para barbearia: o cliente marca sozinho pelo link, 24h, '
        'recebe lembrete no WhatsApp e confirma o horário, e você para de perder cadeira vazia com falta. '
        'Cada barbeiro tem a sua agenda e a comissão já sai calculada.',
    ),
    'Salão de beleza': (
        'Aí no {nome} vocês ainda anotam as clientes no papel ou na planilha?',
        'Sou da Cygna, um sistema de agenda para salão: a cliente agenda sozinha pelo link, 24h, '
        'recebe lembrete e confirma pelo WhatsApp, e cada profissional tem a sua agenda com a comissão calculada. '
        'Também dá pra cobrar sinal por Pix nos serviços mais longos.',
    ),
    'Clínica de estética': (
        'Na {nome} vocês ainda controlam agenda e ficha das pacientes no papel ou em planilha?',
        'Sou da Cygna, um sistema feito para clínica de estética: agenda online 24h, lembrete e confirmação '
        'automáticos pelo WhatsApp, ficha e anamnese de cada paciente, pacotes de sessões e sinal via Pix.',
    ),
    'Nail designer / esmalteria': (
        'Aí na {nome} os horários ainda ficam no caderninho ou na conversa do WhatsApp?',
        'Sou da Cygna, um sistema de agendamento para nail designer: a cliente marca sozinha pelo link, 24h, '
        'recebe lembrete no WhatsApp e você pode cobrar sinal por Pix no alongamento, pra não perder horário com falta.',
    ),
    'Spa / massagem': (
        'Aí no {nome} vocês ainda organizam os horários no papel ou na planilha?',
        'Sou da Cygna, um sistema de agenda para spa e massagem: agendamento online 24h, lembrete e confirmação '
        'pelo WhatsApp, pacotes de sessões e sinal via Pix, tudo num lugar só.',
    ),
    'Depilação': (
        'Aí na {nome} a agenda ainda é no papel ou na planilha?',
        'Sou da Cygna, um sistema de agendamento para depilação: a cliente marca pelo link, 24h, recebe lembrete '
        'e confirma pelo WhatsApp, e você controla pacotes de sessões e a ficha de cada cliente.',
    ),
    'Sobrancelhas / micropigmentação': (
        'Aí na {nome} vocês ainda anotam as clientes no papel ou na planilha?',
        'Sou da Cygna, um sistema de agenda para sobrancelhas e micropigmentação: agendamento online 24h, '
        'lembrete no WhatsApp, ficha e anamnese de cada cliente e sinal via Pix nos procedimentos.',
    ),
    'Lash designer': (
        'Aí na {nome} os horários ainda ficam no caderninho ou na conversa do WhatsApp?',
        'Sou da Cygna, um sistema de agendamento para lash designer: a cliente marca sozinha pelo link, 24h, '
        'recebe lembrete no WhatsApp e paga o sinal por Pix, então a aplicação fica garantida.',
    ),
}
PADRAO = (
    'Aí na {nome} vocês ainda marcam os clientes no papel ou na planilha?',
    'Sou da Cygna, um sistema de agendamento para negócios de beleza: agenda online 24h, lembrete e confirmação '
    'pelo WhatsApp, sinal via Pix e financeiro, tudo num lugar só.',
)

# nome "bonito": tira filial/descrição depois de " - ", " | ", " – " e desfaz CAIXA ALTA
_SEP = re.compile(r'\s+[-|–—:]\s+')


def limpar_nome(nome):
    n = _SEP.split((nome or '').strip())[0].strip(' .,-') or (nome or '').strip()
    if n.isupper() and len(n) > 3:
        n = ' '.join(p if len(p) <= 2 and any(ch.isdigit() for ch in p) else p.capitalize() for p in n.split())
    return n[:45].rstrip()


def elogio(nota, avaliacoes):
    try:
        nota, avaliacoes = float(nota), int(float(avaliacoes))
    except (TypeError, ValueError):
        return ''
    if nota >= 4.7 and avaliacoes >= 15:
        return 'Vi as avaliações de vocês no Google, parabéns pelo trabalho! '
    return ''


def montar(x):
    """Devolve (texto para colar, texto com quebras de linha para o link do WhatsApp)."""
    abertura, solucao = MODELOS.get(x['segmento'], PADRAO)
    nome = limpar_nome(x['nome'])
    oi = 'Oi, tudo bem?'
    partes = [oi + (' ' + elogio(x.get('nota'), x.get('avaliacoes')).strip() if elogio(x.get('nota'), x.get('avaliacoes')) else ''),
              abertura.format(nome=nome),
              solucao,
              OFERTA]
    return ' '.join(partes), '\n\n'.join(partes)
