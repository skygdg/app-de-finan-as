import json
import os
from datetime import datetime
import flet as ft

ARQUIVO_DADOS = "dados_financeiros.json"

# --- LÓGICA DE DADOS (JSON) ---
def carregar_dados():
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"saldo_atual": 0.0, "transacoes": []}

def salvar_dados(dados):
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

# --- INTERFACE E APLICATIVO ---
def main(page: ft.Page):
    page.title = "Meu Controle Financeiro"
    page.window_width = 850
    page.window_height = 700
    
    # Usando string pura para evitar o bug de enumeração
    page.theme_mode = "dark" 
    
    dados = carregar_dados()

    # Componentes globais da interface
    texto_saldo = ft.Text(size=24, weight="bold", color="green")
    texto_a_pagar = ft.Text(size=16, color="red")
    texto_a_receber = ft.Text(size=16, color="blue")
    texto_previsao = ft.Text(size=18, weight="bold")
    
    tabela_transacoes = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Descrição")),
            ft.DataColumn(ft.Text("Valor")),
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Período")),
            ft.DataColumn(ft.Text("Ação")),
        ],
        rows=[]
    )

    def atualizar_dashboard():
        total_receber = 0
        total_a_pagar = 0
        tabela_transacoes.rows.clear()
        
        for t in dados["transacoes"]:
            status_pago = t.get("pago", False)
            tipo = t["tipo"]
            valor = t["valor"]
            
            if tipo == "Receita" and not status_pago:
                total_receber += valor
            elif tipo == "Despesa" and not status_pago:
                total_a_pagar += valor

            if not status_pago:
                botao_acao = ft.IconButton(
                    icon="check_circle_outline",
                    icon_color="green",
                    tooltip="Marcar como Concluído",
                    on_click=lambda e, transacao=t: dar_baixa(transacao)
                )
            else:
                botao_acao = ft.Icon(name="check", color="green")

            cor_tipo = "green" if tipo == "Receita" else "red"
            
            # Formatação de texto riscado se já foi pago
            estilo_texto = ft.TextStyle(decoration="lineThrough") if status_pago else None

            tabela_transacoes.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(t["descricao"], style=estilo_texto)),
                        ft.DataCell(ft.Text(f"R$ {valor:.2f}", color=cor_tipo)),
                        ft.DataCell(ft.Text(tipo, color=cor_tipo)),
                        ft.DataCell(ft.Text(t["periodo"])),
                        ft.DataCell(botao_acao),
                    ]
                )
            )
            
        texto_saldo.value = f"Saldo em Conta: R$ {dados['saldo_atual']:.2f}"
        texto_a_receber.value = f"Total a Receber: R$ {total_receber:.2f}"
        texto_a_pagar.value = f"Total Pendente (A Pagar): R$ {total_a_pagar:.2f}"
        
        saldo_previsto = dados['saldo_atual'] + total_receber - total_a_pagar
        texto_previsao.value = f"Previsão de Saldo Final: R$ {saldo_previsto:.2f}"
        texto_previsao.color = "green" if saldo_previsto >= 0 else "red"
        
        page.update()

    def dar_baixa(transacao):
        transacao["pago"] = True
        if transacao["tipo"] == "Receita":
            dados["saldo_atual"] += transacao["valor"]
        else:
            dados["saldo_atual"] -= transacao["valor"]
            
        salvar_dados(dados)
        atualizar_dashboard()

    # --- ENTRADAS DE DADOS ---
    txt_descricao = ft.TextField(label="Descrição do lançamento", hint_text="Ex: Salário, Aluguel, Academia")
    txt_valor = ft.TextField(label="Valor (R$)", keyboard_type="number")
    
    drop_tipo = ft.Dropdown(
        label="Tipo de Lançamento",
        options=[
            ft.dropdown.Option("R", "Receita (Entrada de Dinheiro)"),
            ft.dropdown.Option("D", "Despesa (Saída de Dinheiro)"),
        ],
        value="D"
    )
    
    drop_periodo = ft.Dropdown(
        label="Periodicidade",
        options=[
            ft.dropdown.Option("Mensal", "Mensal"),
            ft.dropdown.Option("Anual", "Anual"),
            ft.dropdown.Option("Pontual", "Pontual/Único"),
        ],
        value="Mensal"
    )

    def salvar_nova_transacao(e):
        if not txt_descricao.value or not txt_valor.value:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Preencha todos os campos obrigatórios!"))
            page.snack_bar.open = True
            page.update()
            return
        
        try:
            valor_float = float(txt_valor.value.replace(",", "."))
        except ValueError:
            page.snack_bar = ft.SnackBar(ft.Text("❌ Digite um valor numérico válido!"))
            page.snack_bar.open = True
            page.update()
            return

        nova_t = {
            "id": len(dados["transacoes"]) + 1,
            "descricao": txt_descricao.value,
            "valor": valor_float,
            "tipo": "Receita" if drop_tipo.value == "R" else "Despesa",
            "periodo": drop_periodo.value,
            "pago": False,
            "data_cadastro": datetime.now().strftime("%Y-%m-%d")
        }

        dados["transacoes"].append(nova_t)
        salvar_dados(dados)
        
        txt_descricao.value = ""
        txt_valor.value = ""
        
        page.snack_bar = ft.SnackBar(ft.Text("✔️ Lançamento cadastrado! Volte à aba Resumo."))
        page.snack_bar.open = True
        
        atualizar_dashboard()

    txt_saldo_inicial = ft.TextField(label="Atualizar saldo atual do banco", width=200)
    
    def alterar_saldo_banco(e):
        try:
            dados["saldo_atual"] = float(txt_saldo_inicial.value.replace(",", "."))
            salvar_dados(dados)
            txt_saldo_inicial.value = ""
            atualizar_dashboard()
        except ValueError:
            pass

    # --- MONTAGEM DO LAYOUT ---
    aba_resumo = ft.Column([
        ft.Container(
            content=ft.Column([
                texto_saldo,
                texto_a_receber,
                texto_a_pagar,
                ft.Divider(),
                texto_previsao
            ]),
            padding=20,
            border_radius=10,
            bgcolor="surfaceVariant"
        ),
        ft.Text("Lançamentos Registrados", size=20, weight="w500"),
        ft.ListView(controls=[tabela_transacoes], expand=True, spacing=10, height=300)
    ], scroll="auto")

    aba_cadastro = ft.Column([
        ft.Text("Cadastrar Nova Receita ou Despesa", size=20, weight="bold"),
        txt_descricao,
        txt_valor,
        drop_tipo,
        drop_periodo,
        ft.ElevatedButton("Salvar Lançamento", icon="save", on_click=salvar_nova_transacao, bgcolor="blue", color="white"),
        ft.Divider(),
        ft.Text("Configurações de Conta", size=16, weight="w500"),
        ft.Row([
            txt_saldo_inicial,
            ft.ElevatedButton("Atualizar Saldo real", on_click=alterar_saldo_banco)
        ])
    ], spacing=15, scroll="auto")

    abas = ft.Tabs(
        selected_index=0,
        length=2, # O Flet agora exige que você diga a quantidade de abas
        expand=True,
        content=ft.Column(
            expand=True,
            controls=[
                # Aqui vão apenas os "botões" das abas
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Resumo Geral", icon="keyboard_arrow_right"),
                        ft.Tab(label="Cadastrar Conta/Ganho", icon="add_card")
                    ]
                ),
                # Aqui vão os conteúdos visuais na mesma ordem
                ft.TabBarView(
                    expand=True,
                    controls=[
                        aba_resumo,
                        aba_cadastro
                    ]
                )
            ]
        )
    )

    page.add(abas)
    atualizar_dashboard()

ft.run(main)