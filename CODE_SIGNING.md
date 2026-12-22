# Code signing policy / Política de assinatura de código

Free code signing provided by [SignPath.io](https://signpath.io), certificate by [SignPath Foundation](https://signpath.org).

*(Status: not active yet. Until the project is approved, release binaries are unsigned. / Ainda não ativa: até a aprovação, os arquivos saem sem assinatura.)*

## Scope / O que é assinado

- `InventarioDeMaquinas.exe`

Only the file built by GitHub Actions from this public repository (`.github/workflows/release.yml`) is submitted for signing. Manufacturer tools that the program installs on request come from the manufacturers and are not signed with this certificate.

## Team roles / Funções

- Committers and reviewers: [harryson012](https://github.com/harryson012)
- Approvers: [harryson012](https://github.com/harryson012)

Every signing request is approved manually by the approver.

## Privacy policy / Privacidade

This program will not transfer any information to other networked systems unless specifically requested by the user or the person installing or operating it. It contacts Windows Update to compare drivers and GitHub to check for new versions of itself. If the user chooses a team folder, the computer's model, serial number, host name and user name are written to that folder.

O programa consulta o Windows Update para comparar os drivers e o GitHub para procurar versões novas. Se a pessoa escolher uma pasta da equipe, o modelo, o número de série, o hostname e o usuário do computador são gravados nessa pasta. Relatórios de problema só são enviados quando a pessoa confirma no GitHub.
