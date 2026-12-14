"""Gera leads-cygna-sp-capital.xlsx a partir de leads-cygna-todos.csv.

Preserva o que o usuário preencheu (Status, Data, Canal, Observações) lendo a
planilha anterior pela coluna ID (place_id), então pode rodar a cada local coletado.
"""
import csv, os, re, shutil
from urllib.parse import quote
import mensagens
from collections import Counter
from datetime import datetime
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, NamedStyle
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

DIR = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(DIR, 'leads-cygna-sp-capital.xlsx')
BACKUP = os.path.join(DIR, 'leads-cygna-sp-capital.backup.xlsx')

STATUS = ['Não contatado', 'Mensagem enviada', 'Respondeu', 'Interessado', 'Teste criado', 'Virou cliente', 'Sem interesse']
CANAIS = ['Instagram', 'WhatsApp', 'Telefone', 'Presencial']
# status -> cor de fundo da linha (Não contatado fica sem cor)
CORES = {'Mensagem enviada': 'DCE8FB', 'Respondeu': 'FFF2CC', 'Interessado': 'D9F2E3',
         'Teste criado': 'B7E4C7', 'Virou cliente': '74C69D', 'Sem interesse': 'E7E6E6'}

ROXO, ROXO_CLARO = '5B3FD9', 'EEEAFD'
FONTE = 'Arial'

# (cabeçalho, chave, largura)
COLS = [('Nome', 'nome', 30), ('Status', 'status', 18), ('Data contato', 'data', 13), ('Canal', 'canal', 12),
        ('Observações', 'obs', 28), ('Segmento', 'segmento', 24), ('Mensagem (copiar)', 'mensagem', 60), ('WhatsApp', 'whatsapp', 14),
        ('Instagram', 'instagram', 24),
        ('Telefone', 'telefone', 16), ('Tem Instagram', 'tem_ig', 10), ('Tem celular', 'tem_cel', 10),
        ('Nota', 'nota', 7), ('Avaliações', 'avaliacoes', 10), ('Cidade', 'cidade', 18), ('UF', 'uf', 6),
        ('Local buscado', 'local', 18), ('Categoria Google', 'categoria', 24), ('Endereço', 'endereco', 50),
        ('Site', 'website', 30), ('Google Maps', 'link_maps', 11), ('ID', 'place_id', 10)]
COL = {k: get_column_letter(i) for i, (_, k, _) in enumerate(COLS, 1)}
EDITAVEIS = ['status', 'data', 'canal', 'obs']


def anteriores():
    """place_id -> campos editáveis da planilha atual (se já tiver a coluna ID)."""
    if not os.path.exists(SAIDA):
        return {}
    try:
        ws = load_workbook(SAIDA)['Leads']
    except Exception:
        return {}
    head = [c.value for c in ws[1]]
    if 'ID' not in head:
        return {}
    idx = {h: head.index(h) for h in head if h}
    nomes = {k: h for h, k, _ in COLS}
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        pid = row[idx['ID']]
        if not pid:
            continue
        v = {k: row[idx[nomes[k]]] for k in EDITAVEIS if nomes[k] in idx}
        if any(v.get(k) for k in ('data', 'canal', 'obs')) or (v.get('status') or 'Não contatado') != 'Não contatado':
            out[pid] = v
    return out


def wa_link(tel):
    d = re.sub(r'\D', '', tel or '')
    return f'https://wa.me/55{d}' if len(d) in (10, 11) else ''


def wa_link_msg(tel, texto):
    base = wa_link(tel)
    return f'{base}?text={quote(texto)}' if base else ''


def num(v, cast):
    try:
        return cast(float(v)) if v else None
    except ValueError:
        return None


def main():
    salvos = anteriores()
    r = list(csv.DictReader(open(os.path.join(DIR, 'leads-cygna-todos.csv'), encoding='utf-8-sig'), delimiter=';'))
    for x in r:
        x['local'] = x['local_busca'].replace(f" {x['cidade']} {x['uf']}", '').strip() or x['cidade']
    r.sort(key=lambda x: (x['fase'], x['uf'], x['cidade'], x['local'], x['segmento'], x['nome'].lower()))

    wb = Workbook()
    normal = NamedStyle(name='Base', font=Font(name=FONTE, size=10), alignment=Alignment(vertical='center'))
    wb.add_named_style(normal)
    link = Font(name=FONTE, size=10, color=ROXO, underline='single')

    # ---------------- Leads ----------------
    ws = wb.active
    ws.title = 'Leads'
    ws.append([h for h, _, _ in COLS])
    for x in r:
        s = salvos.get(x['place_id'], {})
        cel = x['celular_whatsapp'] == 'sim'
        msg, msg_link = mensagens.montar(x)
        vals = {'status': s.get('status') or 'Não contatado', 'data': s.get('data'), 'canal': s.get('canal'), 'obs': s.get('obs'),
                'nome': x['nome'], 'segmento': x['segmento'], 'instagram': x['instagram'],
                'mensagem': msg,
                'whatsapp': 'Enviar' if cel and wa_link(x['telefone']) else '', 'telefone': x['telefone'],
                'tem_ig': 'Sim' if x['instagram'] else 'Não', 'tem_cel': 'Sim' if cel else 'Não',
                'nota': num(x['nota'], lambda f: round(f, 1)), 'avaliacoes': num(x['avaliacoes'], int),
                'cidade': x['cidade'], 'uf': x['uf'], 'local': x['local'], 'categoria': x['categoria'],
                'endereco': x['endereco'], 'website': x['website'],
                'link_maps': 'Abrir' if x['link_maps'] else '', 'place_id': x['place_id']}
        ws.append([vals[k] for _, k, _ in COLS])
        n = ws.max_row
        if x['instagram']:
            c = ws[f"{COL['instagram']}{n}"]; c.hyperlink = 'https://instagram.com/' + x['instagram'].lstrip('@'); c.font = link
        if vals['whatsapp']:
            c = ws[f"{COL['whatsapp']}{n}"]; c.hyperlink = wa_link_msg(x['telefone'], msg_link); c.font = link
        if x['link_maps']:
            c = ws[f"{COL['link_maps']}{n}"]; c.hyperlink = x['link_maps']; c.font = link
        if x['website']:
            ws[f"{COL['website']}{n}"].hyperlink = x['website']
    last = ws.max_row
    ultima_col = get_column_letter(len(COLS))

    # estilo base, larguras, formatos
    for i, (_, k, w) in enumerate(COLS, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for row in ws.iter_rows(min_row=2, max_row=last):
        for c in row:
            if c.font != link:
                c.style = 'Base'
    for c in ws[COL['data']][1:]:
        c.number_format = 'DD/MM/YYYY'
    for c in ws[COL['nota']][1:]:
        c.number_format = '0.0'
    for k in ('tem_ig', 'tem_cel', 'uf', 'nota', 'avaliacoes', 'whatsapp', 'link_maps', 'data'):
        for c in ws[COL[k]][1:]:
            c.alignment = Alignment(horizontal='center', vertical='center')
    # colunas editáveis com fundo lilás claro para destacar onde preencher
    edit_fill = PatternFill('solid', fgColor=ROXO_CLARO)
    for k in EDITAVEIS:
        for c in ws[COL[k]][1:]:
            c.fill = edit_fill

    # cabeçalho
    ws.row_dimensions[1].height = 30
    for c in ws[1]:
        c.font = Font(name=FONTE, size=10, bold=True, color='FFFFFF')
        c.fill = PatternFill('solid', fgColor=ROXO)
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    sep = Border(right=Side(style='medium', color=ROXO))
    for c in ws[COL['obs']]:
        c.border = sep

    # tabela do Excel (botões de filtro + linhas zebradas)
    t = Table(displayName='Leads', ref=f'A1:{ultima_col}{last}')
    t.tableStyleInfo = TableStyleInfo(name='TableStyleLight1', showRowStripes=True)
    ws.add_table(t)

    # listas suspensas
    dv = DataValidation(type='list', formula1='"' + ','.join(STATUS) + '"', allow_blank=True,
                        errorTitle='Status inválido', error='Escolha um status da lista.')
    dv.add(f"{COL['status']}2:{COL['status']}{last}")
    dc = DataValidation(type='list', formula1='"' + ','.join(CANAIS) + '"', allow_blank=True)
    dc.add(f"{COL['canal']}2:{COL['canal']}{last}")
    dd = DataValidation(type='date', operator='greaterThan', formula1='45000', allow_blank=True,
                        errorTitle='Data inválida', error='Digite a data como 15/10/2026.')
    dd.add(f"{COL['data']}2:{COL['data']}{last}")
    for v in (dv, dc, dd):
        ws.add_data_validation(v)

    # linha colorida conforme o status
    faixa = f'A2:{ultima_col}{last}'
    for st, cor in CORES.items():
        ws.conditional_formatting.add(faixa, FormulaRule(formula=[f'${COL["status"]}2="{st}"'], fill=PatternFill('solid', fgColor=cor, bgColor=cor),
                                                         font=Font(bold=(st == 'Virou cliente'))))

    ws.column_dimensions[COL['place_id']].hidden = True
    ws.freeze_panes = 'B2'  # só o Nome fixo: congelar mais colunas trava a rolagem lateral em tela pequena
    ws.page_setup.orientation = 'landscape'
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.print_title_rows = '1:1'
    ws.sheet_view.zoomScale = 100

    # ---------------- Resumo ----------------
    s = wb.create_sheet('Resumo')
    L = lambda k: f"Leads!${COL[k]}:${COL[k]}"
    h1 = Font(name=FONTE, size=14, bold=True, color=ROXO)
    h2 = Font(name=FONTE, size=11, bold=True, color='FFFFFF')
    h2fill = PatternFill('solid', fgColor=ROXO)
    base = Font(name=FONTE, size=10)
    s.column_dimensions['A'].width = 38
    for col in 'BCDEF':
        s.column_dimensions[col].width = 15

    def titulo(txt):
        s.append([]); s.append([txt]); s[f'A{s.max_row}'].font = Font(name=FONTE, size=12, bold=True, color=ROXO)

    def cab(*cols):
        s.append(list(cols))
        for c in s[s.max_row]:
            if c.value is not None:
                c.font = h2; c.fill = h2fill; c.alignment = Alignment(horizontal='center')

    s.append(['Leads Cygna: resumo']); s['A1'].font = h1
    s.append(['Atualiza sozinho quando você muda o Status na aba Leads.']); s['A2'].font = Font(name=FONTE, size=10, italic=True, color='666666')
    titulo('Como usar')
    for linha in ['1. Na aba Leads, filtre pela seta do cabeçalho (ex.: Tem Instagram = Sim, Status = Não contatado).',
                  '2. Ao chamar alguém, troque o Status na lista e preencha Data contato, Canal e Observações (colunas lilás).',
                  '3. Mensagem: clique em "Enviar" (coluna WhatsApp) e a conversa abre com o texto já digitado; ou copie a célula da coluna Mensagem e cole na conversa.',
                  '4. O texto muda por segmento e traz nome e nota no Google de cada lead. Os modelos ficam na aba Modelos (edite em mensagens.py).',
                  '5. A linha muda de cor conforme o Status. Instagram, WhatsApp e Google Maps são clicáveis.',
                  '6. Não apague a coluna ID (oculta): ela guarda suas marcações quando a coleta adiciona leads novos.']:
        s.append([linha]); s[f'A{s.max_row}'].font = base

    titulo('Base de leads')
    cab('Indicador', 'Qtd', '% do total')
    tot_row = s.max_row + 1
    base_rows = [('Total de leads', f'=COUNTA({L("place_id")})-1'),
                 ('Com Instagram', f'=COUNTIF({L("tem_ig")},"Sim")'),
                 ('Com celular (provável WhatsApp)', f'=COUNTIF({L("tem_cel")},"Sim")'),
                 ('Com Instagram e celular', f'=COUNTIFS({L("tem_ig")},"Sim",{L("tem_cel")},"Sim")'),
                 ('Sem Instagram e sem celular', f'=COUNTIFS({L("tem_ig")},"Não",{L("tem_cel")},"Não")')]
    TOT = f'$B${tot_row}'
    for nome, f in base_rows:
        s.append([nome, f, f'=IFERROR(B{s.max_row + 1}/{TOT},0)'])

    titulo('Contatos (funil)')
    cab('Status', 'Qtd', '% do total')
    for st in STATUS:
        s.append([st, f'=COUNTIF({L("status")},"{st}")', f'=IFERROR(B{s.max_row + 1}/{TOT},0)'])
        if st in CORES:
            s[f'A{s.max_row}'].fill = PatternFill('solid', fgColor=CORES[st])
    s.append(['Já contatados', f'={TOT}-COUNTIF({L("status")},"Não contatado")', f'=IFERROR(B{s.max_row + 1}/{TOT},0)'])
    s[f'A{s.max_row}'].font = Font(name=FONTE, size=10, bold=True)

    def contatados(*crit):
        c = ','.join(crit)
        return f'COUNTIFS({c})-COUNTIFS({c},{L("status")},"Não contatado")'

    def quentes(*crit):
        c = ','.join(crit)
        return '+'.join(f'COUNTIFS({c},{L("status")},"{st}")' for st in ('Interessado', 'Teste criado', 'Virou cliente'))

    titulo('Por segmento')
    cab('Segmento', 'Leads', 'Com Instagram', 'Com celular', 'Contatados', 'Interessados+')
    for seg, _ in Counter(x['segmento'] for x in r).most_common():
        k = f'{L("segmento")},"{seg}"'
        s.append([seg, f'=COUNTIFS({k})', f'=COUNTIFS({k},{L("tem_ig")},"Sim")', f'=COUNTIFS({k},{L("tem_cel")},"Sim")',
                  f'={contatados(k)}', f'={quentes(k)}'])

    titulo('Por cidade')
    cab('Cidade', 'Leads', 'Com Instagram', 'Com celular', 'Contatados', 'Interessados+')
    for (cid, uf), _ in sorted(Counter((x['cidade'], x['uf']) for x in r).items(), key=lambda t: (-t[1], t[0])):
        k = f'{L("cidade")},"{cid}",{L("uf")},"{uf}"'
        s.append([f'{cid} ({uf})', f'=COUNTIFS({k})', f'=COUNTIFS({k},{L("tem_ig")},"Sim")', f'=COUNTIFS({k},{L("tem_cel")},"Sim")',
                  f'={contatados(k)}', f'={quentes(k)}'])

    for row in s.iter_rows(min_row=3):
        for c in row:
            if c.font.name != FONTE:
                c.font = base
            if isinstance(c.value, str) and c.value.startswith('=IFERROR'):
                c.number_format = '0.0%'
            elif isinstance(c.value, str) and c.value.startswith('='):
                c.number_format = '#,##0'
    s.sheet_view.showGridLines = False
    s.append([]); s.append([f'Planilha gerada em {datetime.now():%d/%m/%Y %H:%M} a partir da coleta do Google Maps.'])
    s[f'A{s.max_row}'].font = Font(name=FONTE, size=9, italic=True, color='888888')

    # ---------------- Modelos ----------------
    m = wb.create_sheet('Modelos')
    m.column_dimensions['A'].width = 30
    m.column_dimensions['B'].width = 110
    m.append(['Modelos de mensagem por segmento']); m['A1'].font = h1
    m.append(['{nome} e a frase da nota no Google entram sozinhos em cada lead. Para mudar o texto, edite mensagens.py e gere a planilha de novo.'])
    m['A2'].font = Font(name=FONTE, size=10, italic=True, color='666666')
    m.append([])
    m.append(['Segmento', 'Mensagem']); 
    for c in m[m.max_row]:
        c.font = h2; c.fill = h2fill
    exemplo = {'nome': '{nome}', 'nota': None, 'avaliacoes': None}
    for seg in list(mensagens.MODELOS) + ['Outro (beleza)']:
        texto, _ = mensagens.montar(dict(exemplo, segmento=seg))
        m.append([seg, texto.replace(' {nome}', ' {nome}')])
        m[f'A{m.max_row}'].font = Font(name=FONTE, size=10, bold=True)
        m[f'B{m.max_row}'].font = base
        m[f'A{m.max_row}'].alignment = Alignment(vertical='top')
        m[f'B{m.max_row}'].alignment = Alignment(wrap_text=True, vertical='top')
        m.row_dimensions[m.max_row].height = 75
    m.sheet_view.showGridLines = False

    wb.calculation.fullCalcOnLoad = True
    tmp = SAIDA + '.tmp.xlsx'
    wb.save(tmp)
    try:
        if os.path.exists(SAIDA):
            shutil.copy2(SAIDA, BACKUP)
        os.replace(tmp, SAIDA)
        print(len(r), 'leads,', len(salvos), 'marcações preservadas ->', SAIDA)
    except PermissionError:
        print('planilha aberta no Excel; versão nova em', tmp)


if __name__ == '__main__':
    main()
