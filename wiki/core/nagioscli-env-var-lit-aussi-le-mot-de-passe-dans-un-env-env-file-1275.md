---
id: 1275
title: "NAGIOSCLI / env_var lit aussi le mot de passe dans un .env (env_file)"
status: review
who: "Claude"
due_date: 
updated_at: 2026-12-06T16:04:33
classified_at: 2026-12-06T16:04:27
classified_by: "key:c6597e8c-4d84-44f1-821e-8f9ad6720cf6"
section: core
section_title: "Core"
---

# #1275 — NAGIOSCLI / env_var lit aussi le mot de passe dans un .env (env_file)

Solution propre (ma recommandation) : nagioscli charge lui-même le `.env` du répertoire courant, sans écraser une variable déjà présente dans l'environnement. Il suffit de quelques lignes dans `core/config.py` de ton repo lduchosal/nagioscli, puis d'une release et d'un angel update. Ça marcherait ensuite partout, y compris pour les sessions Claude, dont chaque commande Bash part d'un shell neuf.

## Notes

- Point d'usage actuel : `core/config.py:113-114`, la méthode d'auth `env` lit `os.environ.get(env_var)` (défaut `NAGIOS_PASSWORD`).
- Parser stdlib uniquement (pas de `python-dotenv` : deptry / politique deps minimales) : `KEY=VALUE`, commentaires `#`, lignes vides, guillemets simples/doubles, `export KEY=...` toléré.
- Priorité : variable déjà dans `os.environ` > `.env`. Ne jamais écraser.
- Portage obligatoire côté extension VS Code (`vscode/src/config.js`) + tests, cf. CLAUDE.md.
- Tests unitaires : fichier absent, variable déjà définie (non écrasée), guillemets, commentaires, ligne malformée ignorée.
---

[← retour à core](index.md) · [voir log](../log/2026-12-06.md)
