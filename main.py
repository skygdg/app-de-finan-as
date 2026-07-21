import flet as ft
import database as db
from telas.resumo import criar_tela_resumo
from telas.cadastro import criar_tela_cadastro

def main(page: ft.Page):
    page.title = "Gerenciador Financeiro Pro"
    page.window_width = 850
    page.window_height = 700
    page.theme_mode = "dark"
    
    # Dicionário global da view para trocar funções de atualização entre módulos
    page.data = {}

    # Inicializa as tabelas do SQLite local
    db.init_db()

    # Instancia as estruturas visuais importadas
    aba_resumo = criar_tela_resumo(page)
    aba_cadastro = criar_tela_cadastro(page)

    # Novo padrão estrutural obrigatório para Abas no Flet 0.80+
    abas = ft.Tabs(
        selected_index=0,
        length=2,
        expand=True,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Painel de Resumo", icon="keyboard_arrow_right"),
                        ft.Tab(label="Lançar Transação", icon="add_card")
                    ]
                ),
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
    
    # Executa a carga de dados primária do painel
    if "atualizar_resumo" in page.data:
        page.data["atualizar_resumo"]()

if __name__ == "__main__":
    ft.run(main)