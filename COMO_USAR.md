# Como Usar o Corretor de Endereços

## 🚀 Início Rápido

### 1. Instalação
```bash
pip3 install -r requirements.txt
```

### 2. Execução Básica
```bash
python3 corretor_enderecos.py
```

### 3. Teste Automático
```bash
python3 testar_programa.py
```

## 📋 Preparando seu Arquivo CSV

### Estrutura Recomendada
```csv
nome,cep,endereco,bairro,cidade,estado
João Silva,01310-100,Rua Avenida Paulista 1000,Bela Vista,São Paulo,SP
Maria Santos,20040-007,Rua Avenida Rio Branco 156,Castelo,Rio de Janeiro,RJ
```

### Colunas Obrigatórias
- **CEP**: Coluna com os CEPs (pode ter formato: 01310-100 ou 01310100)
- **Endereço**: Pelo menos uma coluna com informações de endereço

### Colunas Opcionais
- **Nome**: Identificação da pessoa/registro
- **Bairro**: Nome do bairro
- **Cidade**: Nome da cidade
- **Estado**: Sigla do estado (SP, RJ, etc.)

## 🔧 Como Executar

### Opção 1: Interface Interativa
```bash
python3 corretor_enderecos.py
```
O programa irá solicitar:
1. Caminho do arquivo CSV
2. Nome da coluna do CEP (ou Enter para 'cep')
3. Colunas de endereço (ou Enter para detecção automática)

### Opção 2: Uso Programático
```python
from corretor_enderecos import CorretorEnderecos

corretor = CorretorEnderecos()
df_resultado = corretor.analisar_planilha(
    arquivo_csv='meus_enderecos.csv',
    coluna_cep='cep',
    colunas_endereco=['endereco', 'bairro', 'cidade', 'estado']
)
```

## 📊 Resultados Gerados

### 1. Arquivo de Resultados (`resultados_analise_[timestamp].csv`)
Contém todos os dados originais + colunas de análise:
- `cep_limpo`: CEP após limpeza
- `tem_duplicatas`: Se há duplicatas na linha
- `cep_valido`: Se o CEP foi encontrado na API
- `compatibilidade`: Se o endereço é compatível com o CEP
- `motivo_incompatibilidade`: Motivo da incompatibilidade

### 2. Relatório (`relatorio_[timestamp].txt`)
Resumo estatístico com:
- Total de linhas processadas
- CEPs válidos encontrados
- Endereços compatíveis
- Linhas com duplicatas

### 3. Log (`corretor_enderecos.log`)
Log detalhado do processamento para auditoria

## 🎯 Exemplos Práticos

### Exemplo 1: Arquivo Simples
```csv
nome,cep,endereco
João,01310-100,Rua Avenida Paulista 1000
Maria,20040-007,Rua Avenida Rio Branco 156
```

### Exemplo 2: Arquivo Completo
```csv
nome,cep,endereco,bairro,cidade,estado
João Silva,01310-100,Rua Avenida Paulista 1000,Bela Vista,São Paulo,SP
Maria Santos,20040-007,Rua Avenida Rio Branco 156,Castelo,Rio de Janeiro,RJ
```

## ⚠️ Problemas Comuns e Soluções

### 1. CEP Inválido
**Problema**: CEP não encontrado na API
**Solução**: Verifique se o CEP está correto e existe

### 2. Endereço Incompatível
**Problema**: Endereço não corresponde ao CEP
**Solução**: Verifique se o endereço está correto para aquele CEP

### 3. Duplicatas
**Problema**: Informações duplicadas na mesma linha
**Solução**: Revise e remova duplicatas desnecessárias

### 4. Arquivo não Encontrado
**Problema**: Erro ao abrir arquivo CSV
**Solução**: Verifique o caminho e se o arquivo existe

## 🔍 Interpretando os Resultados

### CEPs Válidos ✅
- CEP encontrado na API ViaCEP
- Dados completos disponíveis

### CEPs Inválidos ❌
- CEP não encontrado na API
- Formato incorreto
- CEP inexistente

### Endereços Compatíveis ✅
- Endereço corresponde ao CEP
- Componentes encontrados (logradouro, bairro, cidade, UF)

### Endereços Incompatíveis ⚠️
- Endereço não corresponde ao CEP
- Componentes não encontrados

### Duplicatas 🔄
- Informações repetidas na mesma linha
- Possível erro de entrada de dados

## 📈 Estatísticas Úteis

### Taxa de Sucesso
```
CEPs Válidos / Total de Linhas × 100
```

### Taxa de Compatibilidade
```
Endereços Compatíveis / CEPs Válidos × 100
```

### Taxa de Duplicatas
```
Linhas com Duplicatas / Total de Linhas × 100
```

## 🛠️ Personalização

### Configuração de API
Crie um arquivo `.env`:
```env
VIACEP_API_KEY=sua_chave_api_opcional
```

### Modificar Critérios de Compatibilidade
Edite a função `verificar_compatibilidade_endereco_cep()` no código

### Adicionar Novas Validações
Modifique a classe `CorretorEnderecos` conforme necessário

## 📞 Suporte

### Verificar Logs
```bash
tail -f corretor_enderecos.log
```

### Testar Conectividade
```bash
curl https://viacep.com.br/ws/01310-100/json/
```

### Verificar Dependências
```bash
pip3 list | grep -E "(pandas|requests|python-dotenv)"
```

## 🎉 Pronto!

Agora você tem um sistema completo para analisar e validar endereços em planilhas CSV. O programa irá:

1. ✅ Ler sua planilha CSV
2. ✅ Verificar duplicatas
3. ✅ Validar CEPs via API
4. ✅ Verificar compatibilidade de endereços
5. ✅ Gerar relatórios detalhados

Boa sorte com suas análises de endereços! 🚀

