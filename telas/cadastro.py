import flet as ft
import database as db

def criar_tela_cadastro(page: ft.Page):
    txt_descricao = ft.TextField(label="Descrição do lançamento", hint_text="Ex: Salário, Aluguel, Monitor")
    txt_valor = ft.TextField(label="Valor (R$)", keyboard_type="number")
    
    drop_tipo = ft.Dropdown(
        label="Tipo de Lançamento",
        options=[
            ft.dropdown.Option("Receita", "Receita (Entrada)"),
            ft.dropdown.Option("Despesa", "Despesa (Saída)"),
        ],
        value="Despesa"
    )
    
    drop_periodo = ft.Dropdown(
        label="Periodicidade",
        options=[
            ft.dropdown.Option("Mensal", "Mensal"),
            ft.dropdown.Option("Anual", "Anual"),
            ft.dropdown.Option("Pontual", "Pontual"),
        ],
        value="Pontual"
    )

    def salvar_clique(e):
        if not txt_descricao.value or not txt_valor.value:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Preencha os campos obrigatórios!"))
            page.snack_bar.open = True
            page.update()
            return
        
        try:
            valor_float = float(txt_valor.value.replace(",", "."))
        except ValueError:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Insira um número válido!"))
            page.snack_bar.open = True
            page.update()
            return

        # Envia para o banco (que já altera o saldo total lá dentro)
        db.adicionar_transacao(
            txt_descricao.value,
            valor_float,
            drop_tipo.value,
            drop_periodo.value
        )

        txt_descricao.value = ""
        txt_valor.value = ""
        
        page.snack_bar = ft.SnackBar(ft.Text("✔️ Movimentação salva e saldo recalculado!"))
        page.snack_bar.open = True
        
        # Atualiza o gráfico e dados da outra aba em tempo real
        if "atualizar_resumo" in page.data:
            page.data["atualizar_resumo"]()
            
        page.update()

    txt_saldo_inicial = ft.TextField(label="Forçar Novo Saldo Bancário", width=220)
    
    def ajustar_saldo_clique(e):
        try:
            valor_float = float(txt_saldo_inicial.value.replace(",", "."))
            db.atualizar_saldo_direto(valor_float)
            txt_saldo_inicial.value = ""
            page.snack_bar = ft.SnackBar(ft.Text("✔️ Saldo atualizado manualmente!"))
            page.snack_bar.open = True
            if "atualizar_resumo" in page.data:
                page.data["atualizar_resumo"]()
            page.update()
        except ValueError:
            pass

    return ft.Column([
        ft.Text("Cadastrar Nova Movimentação", size=20, weight="bold"),
        txt_descricao,
        txt_valor,
        drop_tipo,
        drop_periodo,
        ft.ElevatedButton("Salvar Lançamento", icon="save", on_click=salvar_clique, bgcolor="blue", color="white"),
        ft.Divider(),
        ft.Text("Ajuste de Saldo da Conta", size=16, weight="w500"),
        ft.Row([
            txt_saldo_inicial,
            ft.ElevatedButton("Modificar Carteira", on_click=ajustar_saldo_clique)
        ])
    ], spacing=15, scroll="auto")