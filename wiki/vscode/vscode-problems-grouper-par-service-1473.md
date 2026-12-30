---
id: 1473
title: "VSCODE / Problems - grouper par SERVICE"
status: review
who: "Claude"
due_date: 
updated_at: 2026-12-30T17:27:10
classified_at: 2026-12-30T17:27:11
classified_by: "key:c6597e8c-4d84-44f1-821e-8f9ad6720cf6"
section: vscode
section_title: "VS Code extension"
---

# #1473 — VSCODE / Problems - grouper par SERVICE

**TL;DR** — « Service problems » listait `host / service` à plat ; il groupe maintenant par service (pire problème non traité en premier), avec les hosts en enfants.

Dans la vue **Problems** de l'extension VS Code, les problèmes de service sont listés à plat (`host / service`). Les regrouper par **service**, avec les hosts concernés en enfants.

**Avant**

```
Service problems
  host 1 / SERVICE1 WARNING
  host 2 / SERVICE1 CRITICAL
```

**Après**

```
Service problems
  SERVICE 1
    Host 1 WARNING
    Host 2 CRITICAL
```

etc.

## Résolution

### Modifications

- `vscode/src/status.js` : nouvelle fonction pure `groupByService(services)` → `[{ description, services }]`. Elle garde l'ordre d'entrée (celui de `sortServiceProblems`).
- `vscode/src/extension.js` : nouveau nœud `problemservice` entre « Service problems » et les hosts.
  - Libellé = nom du service, description `N host(s)`, déplié par défaut.
  - Icône = icône d'état du pire host du groupe, id `problemservice:<service>`.
  - Les lignes host sous un service (scope `problem`) n'affichent plus que le nom du host.
- `vscode/README.md` : section « Service problems » mise à jour.
- `.gitignore` : `.pdm-python` (pointeur local de PDM, recréé par `pdm run`, que le `git add -A` de `publish.sh` aurait commité).

### Comportements obtenus

```
Service problems          3
  HTTP                    1 host
    web01                 CRITICAL
  DISK                    2 hosts
    web01                 WARNING
    db01                  CRITICAL · downtime
```

- Le service dont le pire problème non traité est le plus grave vient en premier. Dans un groupe : non traités d'abord, puis état le plus grave, puis nom du host.
- Le compteur de « Service problems » reste le nombre de problèmes (pas le nombre de services). Le badge de la vue est inchangé.
- `nagioscli.hideHandled` filtre avant le regroupement, donc un service dont tous les hosts sont traités disparaît.
- Les lignes host gardent `contextValue` `service.problem` / `service.handled` : Force check, Acknowledge et Open in Nagios marchent comme avant. Le nœud service n'a pas d'action (`nodeTarget` → null).

### Garde-fous

- `status.test.js` : `groupByService` (ordre conservé, liste vide).
- `extension.test.js` : nouveau test (ordre des groupes, libellés, icône warning/error, état inconnu sans couleur, enfants, `hideHandled`). Le test existant des items de service est adapté au nouveau niveau.
- `pdm run vscode-check` : biome + tsc + node --test, couverture 100 % lignes / 99,11 % branches.
---

[← retour à vscode](index.md) · [voir log](../log/2026-12-30.md)
