# Corretor de Endereços

Programa em Python para analisar planilhas CSV com endereços, verificar duplicatas e validar CEPs através da API ViaCEP.

## Funcionalidades

- ✅ **Leitura de arquivos CSV**: Suporte a diferentes formatos e codificações
- ✅ **Verificação de duplicatas**: Identifica informações duplicadas na mesma linha
- ✅ **Validação de CEPs**: Consulta a API ViaCEP para verificar CEPs válidos
- ✅ **Compatibilidade de endereços**: Verifica se o endereço da planilha é compatível com o CEP
- ✅ **Relatórios detalhados**: Gera relatórios completos com estatísticas
- ✅ **Logs detalhados**: Registra todo o processamento para auditoria

## Instalação

1. **Clone ou baixe os arquivos do projeto**

2. **Instale as dependências**:
```bash
pip install -r requirements.txt
```

3. **Execute o programa**:
```bash
python corretor_enderecos.py
```

## Como usar

### 1. Preparar o arquivo CSV

Seu arquivo CSV deve conter pelo menos uma coluna com CEPs. Exemplo de estrutura:

```csv
nome,cep,endereco,bairro,cidade,estado
João Silva,01310-100,Rua Avenida Paulista 1000,Bela Vista,São Paulo,SP
Maria Santos,20040-007,Rua Avenida Rio Branco 156,Castelo,Rio de Janeiro,RJ
```

### 2. Executar o programa

Ao executar o programa, você será solicitado a fornecer:

- **Caminho do arquivo CSV**: Localização do arquivo a ser analisado
- **Coluna do CEP**: Nome da coluna que contém os CEPs (padrão: 'cep')
- **Colunas de endereço**: Lista de colunas com informações de endereço (opcional - detecta automaticamente)

### 3. Analisar os resultados

O programa gera três tipos de arquivos:

1. **`resultados_analise_[timestamp].csv`**: Arquivo completo com todos os dados originais + resultados da análise
2. **`relatorio_[timestamp].txt`**: Relatório resumido com estatísticas
3. **`corretor_enderecos.log`**: Log detalhado do processamento

## Estrutura dos resultados

O arquivo de resultados inclui as seguintes colunas adicionais:

- **`cep_limpo`**: CEP após limpeza e validação
- **`tem_duplicatas`**: Indica se há duplicatas na linha
- **`duplicatas_info`**: Detalhes das duplicatas encontradas (JSON)
- **`cep_valido`**: Indica se o CEP foi encontrado na API
- **`dados_cep`**: Dados retornados pela API do CEP (JSON)
- **`compatibilidade`**: Indica se o endereço é compatível com o CEP
- **`motivo_incompatibilidade`**: Motivo da incompatibilidade (se houver)

## Exemplo de uso

```bash
$ python corretor_enderecos.py

=== CORRETOR DE ENDEREÇOS ===
Programa para analisar planilhas CSV com endereços

Digite o caminho do arquivo CSV: exemplo_enderecos.csv
Digite o nome da coluna que contém o CEP (ou pressione Enter para 'cep'): 

Colunas de endereço (separadas por vírgula, ou pressione Enter para detectar automaticamente): 

Iniciando análise do arquivo: exemplo_enderecos.csv
Aguarde...

Análise concluída com sucesso!
Verifique os arquivos gerados:
- resultados_analise_20241201_143022.csv
- relatorio_20241201_143022.txt
- corretor_enderecos.log
```

## Configuração avançada

### Variáveis de ambiente

Crie um arquivo `.env` para configurações opcionais:

```env
VIACEP_API_KEY=sua_chave_api_opcional
```

### Personalização

Você pode modificar o código para:

- Usar outras APIs de CEP
- Ajustar critérios de compatibilidade
- Modificar formato de saída
- Adicionar validações específicas

## Dependências

- **pandas**: Manipulação de dados
- **requests**: Requisições HTTP para API
- **python-dotenv**: Gerenciamento de variáveis de ambiente

## Limitações

- A API ViaCEP tem limite de requisições por minuto
- CEPs muito antigos podem não ser encontrados
- A verificação de compatibilidade é baseada em correspondência de texto

## Suporte

Para dúvidas ou problemas:

1. Verifique o arquivo de log (`corretor_enderecos.log`)
2. Confirme se o arquivo CSV está no formato correto
3. Verifique a conectividade com a internet para consultas à API

## Licença

Este projeto é de código aberto e pode ser usado livremente.
