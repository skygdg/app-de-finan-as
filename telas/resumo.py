import flet as ft
import flet_charts as fch
import database as db

def criar_tela_resumo(page: ft.Page):
    texto_saldo = ft.Text(size=24, weight="bold", color="green")
    texto_tot_receitas = ft.Text(size=14, color="green")
    texto_tot_despesas = ft.Text(size=14, color="red")
    
    # Gráfico de pizza nativo do Flet
    grafico = fch.PieChart(
        sections=[],
        sections_space=2,
        center_space_radius=30,
        height=110
    )
    
    tabela = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Descrição")),
            ft.DataColumn(ft.Text("Valor")),
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Período")),
            ft.DataColumn(ft.Text("Data")),
        ],
        rows=[]
    )
    
    def mudar_filtro(e):
        carregar_dados_tela(drop_filtro.value)

    drop_filtro = ft.Dropdown(
        label="Filtrar Histórico",
        options=[
            ft.dropdown.Option("Todas", "Todas"),
            ft.dropdown.Option("Receitas", "Receitas"),
            ft.dropdown.Option("Despesas", "Despesas"),
        ],
        value="Todas",
        width=180,
    )
    drop_filtro.on_change = mudar_filtro

    def carregar_dados_tela(filtro_atual="Todas"):
        saldo = db.obter_saldo()
        transacoes = db.listar_transacoes(filtro_atual)
        todas_para_calculo = db.listar_transacoes("Todas")
        
        tot_receitas = sum(t["valor"] for t in todas_para_calculo if t["tipo"] == "Receita")
        tot_despesas = sum(t["valor"] for t in todas_para_calculo if t["tipo"] == "Despesa")
        
        texto_saldo.value = f"Saldo em Conta: R$ {saldo:.2f}"
        texto_saldo.color = "green" if saldo >= 0 else "red"
        texto_tot_receitas.value = f" Faturado: + R$ {tot_receitas:.2f}"
        texto_tot_despesas.value = f" Gasto: - R$ {tot_despesas:.2f}"
        
        # Renderização dinâmica do gráfico
        grafico.sections.clear()
        total_movimentado = tot_receitas + tot_despesas
        if total_movimentado > 0:
            p_receitas = (tot_receitas / total_movimentado) * 100
            p_despesas = (tot_despesas / total_movimentado) * 100
            if p_receitas > 0:
                grafico.sections.append(fch.PieChartSection(p_receitas, color="green", radius=15, title=f"{p_receitas:.0f}%"))
            if p_despesas > 0:
                grafico.sections.append(fch.PieChartSection(p_despesas, color="red", radius=15, title=f"{p_despesas:.0f}%"))
        else:
            grafico.sections.append(fch.PieChartSection(100, color="grey", radius=15, title="Vazio"))
            
        # Recarga da Tabela
        tabela.rows.clear()
        for t in transacoes:
            cor = "green" if t["tipo"] == "Receita" else "red"
            tabela.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(t["descricao"])),
                        ft.DataCell(ft.Text(f"R$ {t['valor']:.2f}", color=cor)),
                        ft.DataCell(ft.Text(t["tipo"], color=cor)),
                        ft.DataCell(ft.Text(t["periodo"])),
                        ft.DataCell(ft.Text(t["data"])),
                    ]
                )
            )
        page.update()

    # Registra a função de atualização no escopo global do app
    page.data["atualizar_resumo"] = carregar_dados_tela

    return ft.Column([
        ft.Container(
            content=ft.Row([
                ft.Column([texto_saldo, texto_tot_receitas, texto_tot_despesas], spacing=5),
                ft.VerticalDivider(),
                grafico
            ], alignment="spaceBetween"),
            padding=20,
            border_radius=10,
            bgcolor="surfaceVariant"
        ),
        ft.Row([
            ft.Text("Fluxo de Caixa", size=20, weight="w500"),
            drop_filtro
        ], alignment="spaceBetween"),
        ft.ListView(controls=[tabela], expand=True, spacing=10, height=320)
    ], scroll="auto")