#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para gerar Excel formatado com cores para facilitar análise
"""

import os
import sys
import pandas as pd
from corretor_enderecos import CorretorEnderecos
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

def gerar_excel_formatado():
    """Gera Excel formatado com cores para facilitar análise"""
    
    print("=== GERANDO EXCEL FORMATADO ===")
    print("Arquivo será gerado com cores e formatação para facilitar análise")
    print()
    
    # Verifica se o arquivo existe
    arquivo_real = "ENDEREÇOS - VIPP .csv"
    if not os.path.exists(arquivo_real):
        print(f"Erro: Arquivo '{arquivo_real}' não encontrado!")
        return
    
    try:
        # Cria instância do corretor
        corretor = CorretorEnderecos()
        
        print(f"📁 Analisando arquivo: {arquivo_real}")
        print("🔒 Critério rigoroso ativado (100% de compatibilidade)")
        print("🔧 Normalização inteligente aplicada")
        print()
        
        # Executa análise
        df_resultado = corretor.analisar_planilha(
            arquivo_csv=arquivo_real,
            coluna_cep='CEP',
            colunas_endereco=['LOGRADOURO', 'NÚMERO', 'COMPLEMENTO', 'BAIRRO', 'CIDADE', 'ESTADO']
        )
        
        # Adiciona colunas de status para coloração
        df_resultado['STATUS'] = '✅ VÁLIDO'
        df_resultado['PROBLEMA'] = ''
        
        # Marca CEPs inválidos
        ceps_invalidos = ~df_resultado['cep_valido']
        df_resultado.loc[ceps_invalidos, 'STATUS'] = '❌ CEP INVÁLIDO'
        # Para CEPs inválidos, mostra apenas a mensagem genérica
        for idx in df_resultado[ceps_invalidos].index:
            df_resultado.loc[idx, 'PROBLEMA'] = 'CEP não encontrado na API'
        
        # Marca endereços incompatíveis
        incompatives = (df_resultado['cep_valido']) & (~df_resultado['compatibilidade'])
        df_resultado.loc[incompatives, 'STATUS'] = '⚠️  INCOMPATÍVEL'
        df_resultado.loc[incompatives, 'PROBLEMA'] = df_resultado.loc[incompatives, 'motivo_incompatibilidade']
        
        # Marca duplicatas
        duplicatas = df_resultado['tem_duplicatas']
        df_resultado.loc[duplicatas, 'STATUS'] = '🔄 DUPLICATA'
        df_resultado.loc[duplicatas, 'PROBLEMA'] = 'Informações duplicadas na linha'
        
        # Reorganiza colunas para melhor visualização
        colunas_originais = ['NOME', 'EMAIL', 'LOGRADOURO', 'NÚMERO', 'COMPLEMENTO', 'BAIRRO', 'CIDADE', 'ESTADO', 'CEP']
        colunas_analise = ['STATUS', 'PROBLEMA', 'cep_limpo', 'cep_valido', 'compatibilidade']
        
        # Seleciona apenas as colunas necessárias
        df_final = df_resultado[colunas_originais + colunas_analise]
        
        # Renomeia colunas para melhor entendimento
        df_final = df_final.rename(columns={
            'cep_limpo': 'CEP_LIMPO',
            'cep_valido': 'CEP_VALIDO',
            'compatibilidade': 'ENDERECO_COMPATIVEL'
        })
        
        # Gera timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        nome_arquivo = f'analise_enderecos_{timestamp}.xlsx'
        
        # Cria workbook Excel
        wb = Workbook()
        ws = wb.active
        ws.title = "Análise de Endereços"
        
        # Define cores para formatação
        cores = {
            'valido': PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid'),  # Verde claro
            'cep_invalido': PatternFill(start_color='FFB6C1', end_color='FFB6C1', fill_type='solid'),  # Vermelho claro
            'incompativel': PatternFill(start_color='FFE4B5', end_color='FFE4B5', fill_type='solid'),  # Amarelo claro
            'duplicata': PatternFill(start_color='ADD8E6', end_color='ADD8E6', fill_type='solid'),  # Azul claro
            'header': PatternFill(start_color='4F81BD', end_color='4F81BD', fill_type='solid')  # Azul escuro
        }
        
        # Define fontes
        fonte_header = Font(color='FFFFFF', bold=True)
        fonte_normal = Font(size=10)
        fonte_bold = Font(bold=True)
        
        # Define alinhamento
        alinhamento_centro = Alignment(horizontal='center', vertical='center')
        alinhamento_esquerda = Alignment(horizontal='left', vertical='center')
        
        # Define bordas
        borda = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        # Adiciona cabeçalho
        headers = list(df_final.columns)
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = cores['header']
            cell.font = fonte_header
            cell.alignment = alinhamento_centro
            cell.border = borda
        
        # Adiciona dados
        for row_idx, row in enumerate(dataframe_to_rows(df_final, index=False, header=False), 2):
            for col_idx, value in enumerate(row, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.font = fonte_normal
                cell.alignment = alinhamento_esquerda
                cell.border = borda
                
                # Aplica cores baseado no status
                if col_idx == headers.index('STATUS') + 1:  # Coluna STATUS
                    if value == '✅ VÁLIDO':
                        cell.fill = cores['valido']
                    elif value == '❌ CEP INVÁLIDO':
                        cell.fill = cores['cep_invalido']
                    elif value == '⚠️  INCOMPATÍVEL':
                        cell.fill = cores['incompativel']
                    elif value == '🔄 DUPLICATA':
                        cell.fill = cores['duplicata']
        
        # Ajusta largura das colunas
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)  # Máximo de 50 caracteres
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Cria aba de resumo
        ws_resumo = wb.create_sheet("Resumo")
        
        # Estatísticas
        total = len(df_final)
        validos = len(df_final[df_final['STATUS'] == '✅ VÁLIDO'])
        ceps_invalidos_count = len(df_final[df_final['STATUS'] == '❌ CEP INVÁLIDO'])
        incompatives_count = len(df_final[df_final['STATUS'] == '⚠️  INCOMPATÍVEL'])
        duplicatas_count = len(df_final[df_final['STATUS'] == '🔄 DUPLICATA'])
        
        # Adiciona estatísticas no resumo
        ws_resumo['A1'] = "RESUMO DA ANÁLISE DE ENDEREÇOS"
        ws_resumo['A1'].font = Font(size=16, bold=True)
        ws_resumo['A1'].fill = cores['header']
        ws_resumo['A1'].font = fonte_header
        
        resumo_data = [
            ["Métrica", "Quantidade", "Percentual"],
            ["Total de Registros", total, f"100%"],
            ["✅ Válidos", validos, f"{(validos/total*100):.1f}%"],
            ["❌ CEPs Inválidos", ceps_invalidos_count, f"{(ceps_invalidos_count/total*100):.1f}%"],
            ["⚠️  Incompatíveis", incompatives_count, f"{(incompatives_count/total*100):.1f}%"],
            ["🔄 Duplicatas", duplicatas_count, f"{(duplicatas_count/total*100):.1f}%"]
        ]
        
        for row_idx, row_data in enumerate(resumo_data, 3):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws_resumo.cell(row=row_idx, column=col_idx, value=value)
                cell.font = fonte_normal
                cell.alignment = alinhamento_centro
                cell.border = borda
                if row_idx == 3:  # Cabeçalho do resumo
                    cell.font = fonte_bold
                    cell.fill = PatternFill(start_color='E6E6FA', end_color='E6E6FA', fill_type='solid')
        
        # Adiciona legenda
        ws_resumo['A10'] = "LEGENDA DAS CORES"
        ws_resumo['A10'].font = Font(size=14, bold=True)
        
        legenda_data = [
            ["Cor", "Significado"],
            ["Verde", "✅ VÁLIDO - Endereço 100% compatível com CEP"],
            ["Vermelho", "❌ CEP INVÁLIDO - CEP não encontrado na API"],
            ["Amarelo", "⚠️  INCOMPATÍVEL - CEP válido, mas endereço não corresponde"],
            ["Azul", "🔄 DUPLICATA - Informações duplicadas na linha"]
        ]
        
        for row_idx, row_data in enumerate(legenda_data, 11):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws_resumo.cell(row=row_idx, column=col_idx, value=value)
                cell.font = fonte_normal
                cell.alignment = alinhamento_esquerda
                cell.border = borda
                if row_idx == 11:  # Cabeçalho da legenda
                    cell.font = fonte_bold
                    cell.fill = PatternFill(start_color='E6E6FA', end_color='E6E6FA', fill_type='solid')
        
        # Ajusta largura das colunas do resumo
        ws_resumo.column_dimensions['A'].width = 30
        ws_resumo.column_dimensions['B'].width = 15
        ws_resumo.column_dimensions['C'].width = 15
        
        # Salva arquivo Excel
        wb.save(nome_arquivo)
        
        print("="*80)
        print("📊 RESULTADO DA ANÁLISE")
        print("="*80)
        print(f"📁 Arquivo gerado: {nome_arquivo}")
        print()
        print(f"📈 ESTATÍSTICAS:")
        print(f"   • Total de registros: {total}")
        print(f"   • ✅ Válidos: {validos} ({(validos/total*100):.1f}%)")
        print(f"   • ❌ CEPs inválidos: {ceps_invalidos_count} ({(ceps_invalidos_count/total*100):.1f}%)")
        print(f"   • ⚠️  Incompatíveis: {incompatives_count} ({(incompatives_count/total*100):.1f}%)")
        print(f"   • 🔄 Duplicatas: {duplicatas_count} ({(duplicatas_count/total*100):.1f}%)")
        
        print(f"\n🎨 FORMATAÇÃO APLICADA:")
        print(f"   • Cores por status (verde, vermelho, amarelo, azul)")
        print(f"   • Cabeçalhos destacados")
        print(f"   • Bordas em todas as células")
        print(f"   • Largura das colunas ajustada automaticamente")
        print(f"   • Aba de resumo com estatísticas")
        
        print(f"\n📋 COMO USAR O ARQUIVO:")
        print(f"   1. Abra o arquivo {nome_arquivo} no Excel")
        print(f"   2. Use a aba 'Resumo' para ver estatísticas")
        print(f"   3. Filtre pela coluna 'STATUS' para ver cada tipo de problema")
        print(f"   4. A coluna 'PROBLEMA' mostra o motivo específico")
        print(f"   5. Corrija os endereços marcados com ❌ e ⚠️")
        
        # Mostra alguns exemplos de problemas
        print(f"\n🔍 EXEMPLOS DE PROBLEMAS ENCONTRADOS:")
        
        if ceps_invalidos_count > 0:
            print(f"\n❌ CEPs INVÁLIDOS:")
            exemplos_ceps = df_final[df_final['STATUS'] == '❌ CEP INVÁLIDO'].head(3)
            for idx, row in exemplos_ceps.iterrows():
                print(f"   • {row['NOME']}: CEP '{row['CEP']}' - {row['PROBLEMA']}")
        
        if incompatives_count > 0:
            print(f"\n⚠️  ENDEREÇOS INCOMPATÍVEIS:")
            exemplos_incomp = df_final[df_final['STATUS'] == '⚠️  INCOMPATÍVEL'].head(3)
            for idx, row in exemplos_incomp.iterrows():
                print(f"   • {row['NOME']}: {row['PROBLEMA']}")
        
        if duplicatas_count > 0:
            print(f"\n🔄 DUPLICATAS:")
            exemplos_dup = df_final[df_final['STATUS'] == '🔄 DUPLICATA'].head(3)
            for idx, row in exemplos_dup.iterrows():
                print(f"   • {row['NOME']}: {row['PROBLEMA']}")
        
        print(f"\n✅ Arquivo Excel formatado gerado com sucesso!")
        print(f"📊 Abra {nome_arquivo} para análise detalhada")
        
    except Exception as e:
        print(f"\n❌ Erro durante a geração: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    gerar_excel_formatado()
