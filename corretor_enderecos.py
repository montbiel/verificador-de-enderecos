#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Corretor de Endereços
Programa para analisar planilhas CSV com endereços, verificar duplicatas e validar CEPs
"""

import pandas as pd
import requests
import json
import re
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime
import os
from dotenv import load_dotenv

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('corretor_enderecos.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class CorretorEnderecos:
    def __init__(self):
        """Inicializa o corretor de endereços"""
        load_dotenv()
        self.api_key = os.getenv('VIACEP_API_KEY', '')  # Opcional para ViaCEP
        self.base_url = "https://viacep.com.br/ws"
        
    def limpar_cep(self, cep: str) -> str:
        """
        Remove caracteres especiais do CEP e valida formato
        
        Args:
            cep: CEP a ser limpo
            
        Returns:
            CEP limpo ou string vazia se inválido
        """
        if pd.isna(cep) or cep == '':
            return ''
        
        # Remove caracteres especiais
        cep_limpo = re.sub(r'[^\d]', '', str(cep))
        
        # Verifica se tem 8 dígitos
        if len(cep_limpo) == 8:
            return cep_limpo
        elif len(cep_limpo) == 9 and cep_limpo[4] == '-':
            return cep_limpo.replace('-', '')
        else:
            logger.warning(f"CEP inválido: {cep}")
            return ''
    
    def buscar_cep_api(self, cep: str) -> Optional[Dict]:
        """
        Busca informações do CEP na API ViaCEP
        
        Args:
            cep: CEP a ser consultado
            
        Returns:
            Dicionário com informações do CEP ou None se erro
        """
        if not cep:
            return None
            
        try:
            url = f"{self.base_url}/{cep}/json/"
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if not data.get('erro'):
                    return data
                else:
                    logger.warning(f"CEP não encontrado: {cep}")
                    return {
                        'erro': True,
                        'cep_tentado': cep,
                        'motivo': f'CEP não encontrado na API: {cep}'
                    }
            else:
                logger.error(f"Erro na API: {response.status_code} para CEP {cep}")
                return None
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Erro na requisição para CEP {cep}: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Erro ao decodificar JSON para CEP {cep}: {e}")
            return None
    
    def normalizar_endereco(self, endereco: str) -> str:
        """
        Normaliza endereço para comparação
        
        Args:
            endereco: Endereço a ser normalizado
            
        Returns:
            Endereço normalizado
        """
        if pd.isna(endereco) or endereco == '':
            return ''
        
        # Converte para minúsculas
        endereco = str(endereco).lower()
        
        # Remove acentos
        import unicodedata
        endereco = unicodedata.normalize('NFD', endereco)
        endereco = ''.join(c for c in endereco if unicodedata.category(c) != 'Mn')
        
        # Normaliza variações de logradouros ANTES de remover caracteres especiais
        # Substitui variações de "Rua"
        endereco = re.sub(r'\br\s*:\s*', 'rua ', endereco)  # R: -> rua
        endereco = re.sub(r'\br\s+', 'rua ', endereco)      # R  -> rua
        endereco = re.sub(r'\br\.\s*', 'rua ', endereco)    # R. -> rua
        
        # Substitui variações de "Avenida"
        endereco = re.sub(r'\bav\s*\.\s*', 'avenida ', endereco)  # Av. -> avenida
        endereco = re.sub(r'\bav\s+', 'avenida ', endereco)       # Av  -> avenida
        endereco = re.sub(r'\bavenida\s*:\s*', 'avenida ', endereco)  # Avenida: -> avenida
        
        # Normaliza variações de bairros
        endereco = re.sub(r'\bjd\s+', 'jardim ', endereco)  # Jd -> jardim
        endereco = re.sub(r'\bjd\.\s*', 'jardim ', endereco)  # Jd. -> jardim
        
        # Remove caracteres especiais e espaços extras
        endereco = re.sub(r'[^\w\s]', ' ', endereco)
        endereco = re.sub(r'\s+', ' ', endereco).strip()
        
        return endereco
    
    def _verificar_correspondencia_inteligente(self, componente_api: str, endereco_normalizado: str) -> bool:
        """
        Verifica correspondência inteligente entre componente da API e endereço
        
        Args:
            componente_api: Componente normalizado da API (logradouro ou bairro)
            endereco_normalizado: Endereço normalizado da planilha
            
        Returns:
            True se encontrar correspondência inteligente
        """
        # Verifica correspondência exata primeiro
        if componente_api in endereco_normalizado:
            return True
        
        # Se não encontrou, tenta correspondência por palavras
        palavras_componente = componente_api.split()
        palavras_endereco = endereco_normalizado.split()
        
        # Se o componente tem apenas 1 palavra, usa correspondência exata
        if len(palavras_componente) == 1:
            return componente_api in endereco_normalizado
        
        # Para componentes com múltiplas palavras, verifica se pelo menos 70% das palavras correspondem
        palavras_encontradas = 0
        total_palavras = len(palavras_componente)
        
        for palavra in palavras_componente:
            if palavra in endereco_normalizado:
                palavras_encontradas += 1
        
        # Considera compatível se pelo menos 70% das palavras foram encontradas
        # OU se pelo menos 2 palavras foram encontradas (para casos como "Rua Cristiano Sommer" vs "Rua Christiano Sommer")
        return (palavras_encontradas / total_palavras) >= 0.7 or palavras_encontradas >= 2
    
    def verificar_duplicatas_linha(self, row: pd.Series, colunas_endereco: List[str]) -> Dict:
        """
        Verifica duplicatas na mesma linha
        
        Args:
            row: Linha do DataFrame
            colunas_endereco: Lista de colunas que contêm informações de endereço
            
        Returns:
            Dicionário com informações sobre duplicatas encontradas
        """
        duplicatas = {
            'tem_duplicatas': False,
            'campos_duplicados': [],
            'valores_duplicados': {}
        }
        
        valores = {}
        
        for coluna in colunas_endereco:
            if coluna in row.index:
                valor = str(row[coluna]).strip() if pd.notna(row[coluna]) else ''
                if valor:
                    if valor in valores:
                        duplicatas['tem_duplicatas'] = True
                        if valor not in duplicatas['valores_duplicados']:
                            duplicatas['valores_duplicados'][valor] = []
                        duplicatas['valores_duplicados'][valor].extend([valores[valor], coluna])
                    else:
                        valores[valor] = coluna
        
        # Adiciona campos duplicados encontrados
        for valor, campos in duplicatas['valores_duplicados'].items():
            duplicatas['campos_duplicados'].append({
                'valor': valor,
                'campos': campos
            })
        
        return duplicatas
    
    def verificar_compatibilidade_endereco_cep(self, endereco: str, dados_cep: Dict) -> Dict:
        """
        Verifica se o endereço é 100% compatível com os dados do CEP
        CRITÉRIO RIGOROSO: Todos os componentes devem ser compatíveis
        
        Args:
            endereco: Endereço da planilha
            dados_cep: Dados retornados pela API do CEP
            
        Returns:
            Dicionário com resultado da verificação
        """
        if not endereco or not dados_cep:
            return {
                'compativel': False,
                'motivo': 'Dados insuficientes para verificação'
            }
        
        endereco_normalizado = self.normalizar_endereco(endereco)
        
        # Extrai componentes do endereço da API
        logradouro_api = self.normalizar_endereco(dados_cep.get('logradouro', ''))
        bairro_api = self.normalizar_endereco(dados_cep.get('bairro', ''))
        localidade_api = self.normalizar_endereco(dados_cep.get('localidade', ''))
        uf_api = self.normalizar_endereco(dados_cep.get('uf', ''))
        
        # Verifica compatibilidade
        compatibilidade = {
            'compativel': True,
            'motivo': 'Endereço 100% compatível',
            'detalhes': {
                'logradouro_encontrado': False,
                'bairro_encontrado': False,
                'cidade_encontrada': False,
                'uf_encontrada': False
            },
            'componentes_faltantes': []
        }
        
        # Verifica logradouro com correspondência inteligente
        if logradouro_api:
            if self._verificar_correspondencia_inteligente(logradouro_api, endereco_normalizado):
                compatibilidade['detalhes']['logradouro_encontrado'] = True
            else:
                compatibilidade['componentes_faltantes'].append('logradouro')
        
        # Verifica bairro com correspondência inteligente
        if bairro_api:
            if self._verificar_correspondencia_inteligente(bairro_api, endereco_normalizado):
                compatibilidade['detalhes']['bairro_encontrado'] = True
            else:
                compatibilidade['componentes_faltantes'].append('bairro')
        
        # Verifica cidade
        if localidade_api and localidade_api in endereco_normalizado:
            compatibilidade['detalhes']['cidade_encontrada'] = True
        elif localidade_api:
            compatibilidade['componentes_faltantes'].append('cidade')
        
        # Verifica UF
        if uf_api and uf_api in endereco_normalizado:
            compatibilidade['detalhes']['uf_encontrada'] = True
        elif uf_api:
            compatibilidade['componentes_faltantes'].append('estado')
        
        # CRITÉRIO RIGOROSO: TODOS os componentes disponíveis na API devem ser encontrados
        componentes_disponiveis = [comp for comp in ['logradouro', 'bairro', 'cidade', 'estado'] 
                                 if any([
                                     (comp == 'logradouro' and logradouro_api),
                                     (comp == 'bairro' and bairro_api),
                                     (comp == 'cidade' and localidade_api),
                                     (comp == 'estado' and uf_api)
                                 ])]
        
        componentes_encontrados = sum(compatibilidade['detalhes'].values())
        
        # Se não encontrou TODOS os componentes disponíveis, é incompatível
        if componentes_encontrados < len(componentes_disponiveis):
            compatibilidade['compativel'] = False
            if compatibilidade['componentes_faltantes']:
                # Cria mensagem detalhada com o que a API retornou
                detalhes_problema = []
                for componente in compatibilidade['componentes_faltantes']:
                    if componente == 'logradouro' and logradouro_api:
                        detalhes_problema.append(f"Logradouro (API: {dados_cep.get('logradouro', 'N/A')})")
                    elif componente == 'bairro' and bairro_api:
                        detalhes_problema.append(f"Bairro (API: {dados_cep.get('bairro', 'N/A')})")
                    elif componente == 'cidade' and localidade_api:
                        detalhes_problema.append(f"Cidade (API: {dados_cep.get('localidade', 'N/A')})")
                    elif componente == 'estado' and uf_api:
                        detalhes_problema.append(f"Estado (API: {dados_cep.get('uf', 'N/A')})")
                    else:
                        detalhes_problema.append(componente)
                
                componentes_faltantes = '; '.join(detalhes_problema)
                compatibilidade['motivo'] = f'Componentes incompatíveis: {componentes_faltantes}'
            else:
                compatibilidade['motivo'] = 'Endereço não corresponde ao CEP'
        elif componentes_encontrados == 0:
            compatibilidade['compativel'] = False
            compatibilidade['motivo'] = 'Nenhum componente do endereço encontrado'
        
        return compatibilidade
    
    def analisar_planilha(self, arquivo_csv: str, coluna_cep: str = 'cep', 
                         colunas_endereco: List[str] = None) -> pd.DataFrame:
        """
        Analisa a planilha CSV e retorna resultados
        
        Args:
            arquivo_csv: Caminho para o arquivo CSV
            coluna_cep: Nome da coluna que contém o CEP
            colunas_endereco: Lista de colunas que contêm informações de endereço
            
        Returns:
            DataFrame com resultados da análise
        """
        try:
            # Lê o arquivo CSV
            df = pd.read_csv(arquivo_csv, encoding='utf-8')
            logger.info(f"Arquivo carregado com {len(df)} linhas")
            
            # Se não especificadas, tenta identificar colunas de endereço
            if colunas_endereco is None:
                colunas_endereco = [col for col in df.columns if any(
                    palavra in col.lower() for palavra in ['endereco', 'rua', 'logradouro', 'bairro', 'cidade', 'estado', 'uf']
                )]
                if not colunas_endereco:
                    colunas_endereco = df.columns.tolist()
            
            # Adiciona colunas de resultado
            df['cep_limpo'] = df[coluna_cep].apply(self.limpar_cep)
            df['tem_duplicatas'] = False
            df['duplicatas_info'] = ''
            df['cep_valido'] = False
            df['dados_cep'] = ''
            df['compatibilidade'] = False
            df['motivo_incompatibilidade'] = ''
            
            resultados = []
            
            for idx, row in df.iterrows():
                logger.info(f"Processando linha {idx + 1}/{len(df)}")
                
                # Verifica duplicatas
                duplicatas = self.verificar_duplicatas_linha(row, colunas_endereco)
                df.at[idx, 'tem_duplicatas'] = duplicatas['tem_duplicatas']
                df.at[idx, 'duplicatas_info'] = json.dumps(duplicatas, ensure_ascii=False)
                
                # Busca CEP na API
                cep_limpo = row['cep_limpo']
                if cep_limpo:
                    dados_cep = self.buscar_cep_api(cep_limpo)
                    if dados_cep:
                        df.at[idx, 'cep_valido'] = True
                        df.at[idx, 'dados_cep'] = json.dumps(dados_cep, ensure_ascii=False)
                        
                        # Verifica compatibilidade do endereço
                        endereco_completo = ' '.join([
                            str(row[col]) for col in colunas_endereco 
                            if col in row.index and pd.notna(row[col])
                        ])
                        
                        compatibilidade = self.verificar_compatibilidade_endereco_cep(
                            endereco_completo, dados_cep
                        )
                        
                        df.at[idx, 'compatibilidade'] = compatibilidade['compativel']
                        df.at[idx, 'motivo_incompatibilidade'] = compatibilidade['motivo']
                        
                        resultados.append({
                            'linha': idx + 1,
                            'cep': cep_limpo,
                            'endereco_planilha': endereco_completo,
                            'endereco_api': f"{dados_cep.get('logradouro', '')}, {dados_cep.get('bairro', '')}, {dados_cep.get('localidade', '')}-{dados_cep.get('uf', '')}",
                            'compativel': compatibilidade['compativel'],
                            'tem_duplicatas': duplicatas['tem_duplicatas']
                        })
                    else:
                        df.at[idx, 'cep_valido'] = False
                        df.at[idx, 'motivo_incompatibilidade'] = 'CEP não encontrado na API'
                else:
                    df.at[idx, 'motivo_incompatibilidade'] = 'CEP inválido ou vazio'
            
            # Salva resultados
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            df.to_csv(f'resultados_analise_{timestamp}.csv', index=False, encoding='utf-8')
            
            # Cria relatório resumido
            self.gerar_relatorio(df, resultados, timestamp)
            
            return df
            
        except FileNotFoundError:
            logger.error(f"Arquivo não encontrado: {arquivo_csv}")
            raise
        except Exception as e:
            logger.error(f"Erro ao processar arquivo: {e}")
            raise
    
    def gerar_relatorio(self, df: pd.DataFrame, resultados: List[Dict], timestamp: str):
        """
        Gera relatório resumido da análise
        
        Args:
            df: DataFrame com resultados
            resultados: Lista de resultados detalhados
            timestamp: Timestamp para nome do arquivo
        """
        total_linhas = len(df)
        ceps_validos = df['cep_valido'].sum()
        enderecos_compatives = df['compatibilidade'].sum()
        linhas_com_duplicatas = df['tem_duplicatas'].sum()
        
        relatorio = f"""
RELATÓRIO DE ANÁLISE DE ENDEREÇOS
=================================
Data/Hora: {datetime.now().strftime("%d/%m/%Y %H:%M:%S")}

RESUMO GERAL:
- Total de linhas processadas: {total_linhas}
- CEPs válidos encontrados: {ceps_validos} ({(ceps_validos/total_linhas*100):.1f}%)
- Endereços compatíveis com CEP: {enderecos_compatives} ({(enderecos_compatives/total_linhas*100):.1f}%)
- Linhas com duplicatas: {linhas_com_duplicatas} ({(linhas_com_duplicatas/total_linhas*100):.1f}%)

DETALHES:
- CEPs inválidos: {total_linhas - ceps_validos}
- Endereços incompatíveis: {ceps_validos - enderecos_compatives}

ARQUIVOS GERADOS:
- resultados_analise_{timestamp}.csv: Arquivo completo com todos os resultados
- corretor_enderecos.log: Log detalhado do processamento
        """
        
        with open(f'relatorio_{timestamp}.txt', 'w', encoding='utf-8') as f:
            f.write(relatorio)
        
        print(relatorio)
        logger.info("Relatório gerado com sucesso")


def main():
    """Função principal do programa"""
    print("=== CORRETOR DE ENDEREÇOS ===")
    print("Programa para analisar planilhas CSV com endereços")
    print()
    
    # Solicita informações do usuário
    arquivo_csv = input("Digite o caminho do arquivo CSV: ").strip()
    
    if not os.path.exists(arquivo_csv):
        print(f"Erro: Arquivo '{arquivo_csv}' não encontrado!")
        return
    
    coluna_cep = input("Digite o nome da coluna que contém o CEP (ou pressione Enter para 'cep'): ").strip()
    if not coluna_cep:
        coluna_cep = 'cep'
    
    print("\nColunas de endereço (separadas por vírgula, ou pressione Enter para detectar automaticamente):")
    colunas_input = input().strip()
    
    colunas_endereco = None
    if colunas_input:
        colunas_endereco = [col.strip() for col in colunas_input.split(',')]
    
    # Executa análise
    try:
        corretor = CorretorEnderecos()
        print(f"\nIniciando análise do arquivo: {arquivo_csv}")
        print("Aguarde...")
        
        df_resultado = corretor.analisar_planilha(arquivo_csv, coluna_cep, colunas_endereco)
        
        print("\nAnálise concluída com sucesso!")
        print("Verifique os arquivos gerados:")
        print("- resultados_analise_[timestamp].csv")
        print("- relatorio_[timestamp].txt")
        print("- corretor_enderecos.log")
        
    except Exception as e:
        print(f"\nErro durante a análise: {e}")
        logger.error(f"Erro na execução principal: {e}")


if __name__ == "__main__":
    main()
