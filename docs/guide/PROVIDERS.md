# Ligar um modelo ao `rewrite`

O `rewrite` funciona com qualquer comando que leia o prompt no stdin e escreva a resposta no stdout, ou com um servidor no formato chat-completions. Sem `--cmd`, `--api-url` ou `--emulate`, nenhum texto sai da máquina.

## Ver o ciclo sem credencial

O repositório traz um **stub determinístico** (não é um modelo: só remove duas fórmulas). O provider roda num diretório temporário vazio, então passe o caminho absoluto.

```powershell
voznativa rewrite examples\quickstart\original.txt --cmd "python $PWD\examples\quickstart\stub_provider.py"
```

```bash
voznativa rewrite examples/quickstart/original.txt --cmd "python $PWD/examples/quickstart/stub_provider.py"
```

Caminho com espaços: use a forma JSON, `--cmd '["python", "C:/caminho com espaço/stub_provider.py"]'`. No Git Bash do Windows, `$PWD` começa com `/c/`, que o Python não encontra: use `C:/...`.

## Com um agente

Consome a sua conta e envia o texto ao provedor do modelo.

```bash
voznativa rewrite texto.txt --cmd '["claude", "-p", "--tools", ""]' --judge-cmd '["claude", "-p", "--tools", ""]' \
  --provider-env minimal --provider-env-allow ANTHROPIC_API_KEY
```

Desligue as ferramentas do agente (`--tools ""`): o diretório temporário **não é sandbox**.

Escritor e juiz do mesmo modelo, ou do mesmo CLI de agente sem prova de modelo diferente, contam como autoavaliação e não aprovam nada. Juiz de relação desconhecida também não aprova. Modelo diferente do mesmo fornecedor aprova com independência parcial registrada ([migração](../releases/v0.10/MIGRATION.md)).

## Com um servidor local

Ollama, llama.cpp (`llama-server`) ou LM Studio, sem chave e sem o texto sair da máquina:

```bash
voznativa rewrite texto.txt --api-url http://localhost:11434/v1 --api-model <modelo>
```

Endereço que não seja local é recusado sem `--api-allow-remote`. A chave, quando houver, vem da variável indicada em `--api-key-env`. O adapter foi testado contra um servidor HTTP local com respostas fixas; execução com modelo local real ainda não foi registrada ([integrações](../releases/v0.9/INTEGRATIONS.md)).

## Não repetir as opções

`voznativa config` mostra o caminho do arquivo do usuário e de onde vem cada valor. Precedência: flag > `.voznativa.toml` do projeto > arquivo do usuário > padrão. O arquivo do projeto **não pode** definir `cmd`, `judge_cmd` nem o ambiente do provider: um repositório clonado não escolhe o que roda na sua máquina.

```toml
# arquivo do usuário, por exemplo %APPDATA%\voznativa\config.toml ou ~/.config/voznativa/config.toml
[rewrite]
cmd = '["claude", "-p", "--tools", ""]'
provider_env = "minimal"
max_calls = 60
```

`voznativa rewrite texto.txt --dry-run` mostra o plano, as unidades e o teto de chamadas sem iniciar o provider. `voznativa doctor` confere se o comando configurado existe e está isolado, sem chamá-lo; `--probe-provider` faz uma chamada real, que pode custar.
