# Kick Chat Auto

Aplicativo desktop em Python para automatizar o envio periódico de mensagens em um chat aberto no navegador. A interface permite definir a posição do campo de mensagem, cadastrar mensagens (uma por linha), escolher o intervalo e iniciar/parar o envio.

## Recursos

- Interface gráfica feita com Tkinter.
- Captura da posição do campo de mensagem após uma contagem de 5 segundos.
- Escolha aleatória entre as mensagens cadastradas.
- Intervalo configurável, com mínimo de 10 minutos.
- Botões para iniciar, parar e enviar uma mensagem de teste.
- Indicador de status e contagem regressiva para o próximo envio.

## Requisitos

- Windows.
- Python 3.10 ou superior.
- Navegador aberto na página da live e com o chat visível.

## Instalação

No terminal, dentro da pasta do projeto:

```bash
py -m pip install -r requirements.txt
```

## Como executar

```bash
py kick_chat_auto.py
```

## Como usar

1. Abra a live desejada no navegador e deixe o campo de mensagem do chat visível.
2. Clique em **Capturar posição do chat (5 segundos)**.
3. Durante a contagem, mova o mouse para dentro do campo onde as mensagens são digitadas.
4. Cadastre suas mensagens, colocando uma em cada linha.
5. Defina o intervalo (mínimo de 10 minutos).
6. Use **Enviar teste** para conferir a posição e, se estiver tudo correto, clique em **Iniciar**.
7. Para encerrar os envios, clique em **Parar**.

O programa só envia mensagens enquanto estiver em execução. Ele não envia nada automaticamente ao ser aberto.

## Dependência

O projeto usa [PyAutoGUI](https://pyautogui.readthedocs.io/) para controlar o mouse e o teclado. O Tkinter normalmente já acompanha a instalação do Python no Windows.

## Aviso

Este projeto automatiza interações pela interface do navegador; não utiliza uma API oficial da Kick. Use com responsabilidade e verifique as regras e os termos da plataforma e da comunidade em que estiver participando. A automação pode não ser permitida em determinados contextos.

## Licença

Nenhuma licença foi adicionada ao repositório. Todos os direitos permanecem com o autor, salvo indicação posterior.
