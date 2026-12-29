# Experimentar e instalar o NEXORA OS

[English](INSTALL.en.md)

**Estado atual.** Confira o PROJECT_STATUS.md antes de usar uma imagem. O código-fonte de desenvolvimento não tem uma versão certificada para notebook. Comece pelo procedimento descartável no QEMU descrito no BUILD.md. Mantenha backups e qualquer chave de recuperação do BitLocker separados do computador.

## Experimentar a sessão ao vivo

Para uma imagem candidata que você compilou, execute `sha256sum -c SHA256SUMS` no diretório da versão. No Windows, execute `Get-FileHash -Algorithm SHA256 .\nexora-os-x86_64.iso` e compare todos os 64 caracteres hexadecimais com a entrada da ISO. Use uma soma de verificação obtida de uma fonte confiável.

Depois da aceitação na máquina virtual, prepare um pendrive reserva cujo conteúdo possa ser perdido. Rufus: selecione esse pendrive e a ISO, selecione o modo de imagem DD se for oferecido, revise o destino e confirme. Balena Etcher: escolha Flash from file, selecione o pendrive reserva, verifique a capacidade dele, grave e aguarde a verificação. Esses caminhos de gravação bruta ainda aguardam teste com esta imagem. Se você já usa o Ventoy, copie a ISO para o volume de dados dele e escolha-a no menu de inicialização. Instalar o próprio Ventoy reparticiona o pendrive. A entrada de loopback do GRUB do NEXORA e a compatibilidade com o Ventoy ainda precisam de teste de ponta a ponta.

A cadeia de inicialização não é assinada. Use UEFI com o Secure Boot desligado para esta imagem candidata. Alterar as configurações de firmware num notebook com Windows pode disparar a recuperação do BitLocker. Use o menu de inicialização única para o USB. Escolha **Try NEXORA OS**. Teste Wi-Fi, áudio, toque, rotação, o teclado na tela, suspender e retomar antes de considerar a instalação.

## Instalação

1. Abra **NEXORA Install NEXORA OS** pelo lançador ou **Install NEXORA OS** pelo Welcome. Escolha o idioma instalado, o fuso horário e o teclado. O Wi-Fi é opcional para a instalação.
2. Selecione o disco pelo modelo, capacidade e caminho do dispositivo. **Erase entire disk** substitui a tabela de partições dele e destrói todas as suas partições. **Use unallocated GPT space** cria uma partição EFI separada de 1 GiB e uma partição raiz dentro da região livre selecionada. Ajuste o MiB inicial e o tamanho dela para uma extensão manual. Reserve pelo menos 25 GiB. A raiz usa Btrfs por padrão. Você pode escolher ext4 ou ativar o LUKS e informar uma senha de disco separada.
3. Para um disco compartilhado com o Windows, use apenas uma região GPT não alocada já existente. A revisão identifica partições EFI e compatíveis com o Windows. Sondagens somente leitura procuram o Windows Boot Manager em FAT e uma estrutura (hive) do Registro do Windows em NTFS legível. Volumes criptografados podem mostrar apenas o tipo da partição. O instalador cria uma nova ESP e mantém a ESP do Windows no lugar. Ele não consegue encolher sistemas de arquivos existentes. A preservação do dual-boot aguarda teste em disco descartável. Pare se qualquer partição do Windows ou de recuperação estiver listada para apagamento.
4. Informe o nome de usuário e a senha da sua nova conta. Revise **cada** operação planejada. Digite a confirmação de dispositivo exibida e escolha **Install NEXORA OS** apenas quando o modelo e as operações corresponderem à sua intenção. Feche ou cancele antes deste ponto para deixar o destino intacto.
5. Mantenha a máquina ligada durante o particionamento e a instalação dos pacotes. Reinicie apenas depois da mensagem de conclusão. Remova o USB ao reiniciar. Entre como seu novo usuário. Abra o Update Manager para fazer uma atualização completa do sistema depois de conectar à Internet.

Se a área de trabalho não iniciar, escolha **NEXORA recovery console** no GRUB ou pressione Ctrl+Alt+F2. O console ao vivo entra como o usuário ao vivo restrito. Execute `startx /usr/bin/nexora-install -- :1` ali para uma sessão do instalador em X11. Se os gráficos ainda falharem, pare antes de escrever no disco. Depois de uma instalação interrompida, inspecione a tabela de partições novamente a partir de uma sessão ao vivo recém-iniciada. Dados apagados não são restaurados ao cancelar ou reiniciar.
