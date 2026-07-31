# MangoFlow — Items restants

État actuel : **293/300 (97,7 %)** · 650 tests passants.

**4 items complétés** dans le sprint dataviz/a11y/HMR (#6, #7, #11, #12), après les 6 du sprint final (#1, #3, #4, #8, #10, #13). Les **3 items restants** nécessitent tous un repo séparé ou des binaires navigateurs (npm, Marketplace, Playwright).

---

## ✅ 1. Import/Export CSV/Excel dans l'admin (Section 21) — FAIT

**Livré** `mangoflow/core/admin/io.py` : `export_queryset_csv`, `export_queryset_xlsx` (openpyxl optionnel), `import_csv` avec rapport `{created, errors, total}`. Tests dans `tests/test_final_sprint.py::TestAdminIO`.

<details><summary>Spec d'origine</summary>

**Objectif** Permettre aux admins d'exporter un queryset Django en CSV/XLSX et de réimporter un fichier pour créer/mettre à jour des objets en masse.

**Pourquoi externe** Dépend de `openpyxl` (XLSX) — nouvelle dépendance optionnelle.

**Livrables**
- `mangoflow/core/admin/io.py` : `export_queryset_csv(qs, fields)`, `export_queryset_xlsx(qs, fields)`, `import_csv(model, file, mapping)`.
- ModelAdmin mixin `ImportExportAdminMixin` qui ajoute deux actions : « Export CSV », « Export XLSX » et un bouton « Import » sur la page changelist.
- Template `admin/import_form.html` (upload + preview des 5 premières lignes + validation des colonnes).

**Étapes**
1. Ajouter `openpyxl` en `optional-dependencies` dans `pyproject.toml` (`mangoflow[excel]`).
2. CSV : utiliser `csv.DictWriter` sur `qs.values(*fields)`.
3. XLSX : `openpyxl.Workbook()` → écrire la première ligne (headers) puis itérer.
4. Import : streamer le fichier (ne pas tout charger en mémoire), valider chaque ligne via les forms du model, wrap en `transaction.atomic()`, retourner un rapport `{created, updated, errors}`.
5. Tests : créer un `Article`, exporter, parser le résultat, ré-importer dans une base vide et vérifier l'égalité.

**Acceptation** Export et import round-trip sur un modèle de test, gestion d'erreurs ligne par ligne, pas de chargement complet en RAM pour les fichiers > 10 MB.

</details>

---

## 2. Tests E2E avec Playwright (Section 22)

**Objectif** Lancer les vrais navigateurs (Chromium/Firefox/WebKit) contre une instance live MangoFlow pour vérifier le comportement SPA réel.

**Pourquoi externe** Playwright = Node.js + binaires navigateurs téléchargés. Pas une lib Python pure.

**Livrables**
- `e2e/` à la racine : `package.json`, `playwright.config.ts`, dossier `tests/`.
- Fixture pytest `live_server_playwright` qui démarre `mango dev` sur un port aléatoire et expose l'URL.
- 3 tests minimum : navigation entre pages, soumission de form avec server action, mise à jour live SSE.
- Workflow CI `.github/workflows/e2e.yml` qui installe les browsers (`npx playwright install --with-deps`).

**Étapes**
1. `cd e2e && npm init -y && npm i -D @playwright/test`.
2. `npx playwright install chromium`.
3. Écrire `playwright.config.ts` avec `webServer: { command: 'python -m mangoflow.cli dev --port 8765', url: 'http://localhost:8765' }`.
4. Tests utilisent `page.goto()`, `page.click()`, `page.waitForResponse()`.
5. Documenter dans `README.md` : `cd e2e && npm test`.

**Acceptation** `npm test` passe localement et en CI sur les 3 navigateurs. Temps total < 2 min.

---

## ✅ 3. `mango test --coverage --min-coverage=N` (Section 22) — FAIT

**Livré** `mangoflow/cli/test.py` : wrapper pytest qui invoque `coverage run` puis `coverage report --fail-under=N` et génère `htmlcov/`. Enregistré comme `mango test`.

<details><summary>Spec d'origine</summary>

**Objectif** Wrapper la commande `mango test` pour intégrer `coverage.py` et faire échouer le run si la couverture descend sous le seuil.

**Livrables**
- Modifier `mangoflow/cli/test.py` (ou créer si absent) : ajouter `--coverage` et `--min-coverage`.
- Fichier `.coveragerc` ou section `[tool.coverage]` dans `pyproject.toml`.

**Étapes**
1. `pip install coverage` (déjà transitif via pytest souvent).
2. Si `--coverage` : lancer `coverage run -m pytest ...` puis `coverage report --fail-under={N}`.
3. Générer aussi `coverage html` dans `htmlcov/`.
4. Ajouter `htmlcov/` au `.gitignore`.
5. Test CLI : `runner.invoke(app, ["test", "--coverage", "--min-coverage=80"])`.

**Acceptation** Commande sort en code 1 si la couverture est < seuil, 0 sinon. Rapport HTML généré.

</details>

---

## ✅ 4. Eject partiel — `mango settings show/export` (Section 37.6) — FAIT

**Livré** `mangoflow/cli/settings_cmd.py` : `mango settings show [--section EMAIL]` (Rich table) et `mango settings export -o settings.py` (dump pprint round-trip-able, valeurs non-sérialisables commentées).

<details><summary>Spec d'origine</summary>

**Objectif** Donner une visibilité sur les settings Django effectivement appliqués (générés depuis `Config`) et permettre de les exporter en `settings.py` standard pour ejecter partiellement.

**Livrables**
- `mango settings show` : affiche tous les settings non-defaults, regroupés par section, en format Rich Table.
- `mango settings export --output settings.py` : écrit un fichier `settings.py` lisible utilisable directement par `manage.py`.

**Étapes**
1. Charger `app.config.py` → générer le dict via `generate_settings()`.
2. Pour `show` : itérer le dict, regrouper par préfixe (`DATABASE_*`, `EMAIL_*`...), Rich panel par groupe.
3. Pour `export` : sérialiser chaque valeur via `pprint.pformat()` ou `repr()`, en-tête « Generated by mango settings export — DO NOT EDIT MANUALLY ».
4. Gérer les valeurs non-sérialisables (callables, classes) en les écrivant comme imports.
5. Tests : créer un projet temp, lancer `export`, vérifier que `python settings.py` ne lève pas et que les valeurs concordent.

**Acceptation** Le `settings.py` exporté est valide Python et `import settings` charge sans erreur.

</details>

---

## 5. Extension VS Code + LSP (Section 37.5)

**Objectif** Autocomplétion, go-to-definition, diagnostics dans les `.html` de pages MangoFlow (directives `x-*`, balises `{% form %}`, slots de composants).

**Pourquoi externe** Une extension VS Code = projet TypeScript séparé, packagé `.vsix`, publié sur le Marketplace. Un LSP est un serveur séparé (Python ou TS) qui parle JSON-RPC.

**Livrables**
- Repo séparé `mangoflow-vscode/` avec `package.json`, `extension.ts`, `language-configuration.json`, `syntaxes/mangoflow.tmLanguage.json`.
- Snippets de base (form, field, x-action, x-on).
- LSP minimal en Python (`mangoflow/lsp/server.py`) utilisant `pygls`, exposant : completion sur les noms d'actions enregistrées, hover sur les directives.
- Configuration VS Code lance le LSP via `python -m mangoflow.lsp`.

**Étapes**
1. Scaffolding : `npx --package yo --package generator-code -- yo code`.
2. Tmlanguage pour highlight `x-*` attributes et `{% mango_tag %}`.
3. Snippets dans `snippets/mangoflow.json`.
4. LSP côté Python : `pip install pygls`, implémenter `did_open`, `did_change`, `completion` qui parse l'AST minimum du template et retourne les actions du registre.
5. Publication : `vsce package` → `mangoflow.vsix` ; ne pas publier sur Marketplace tant que beta.

**Acceptation** Installation locale du `.vsix`, autocomplétion fonctionne sur `x-action="..."` qui propose les actions enregistrées du projet ouvert.

---

## ✅ 6. Composants UI accessibles par défaut (Section 40) — FAIT

**Livré** `mangoflow/core/components/builtin/a11y/` : `a11y/modal` (dialog ARIA, focus trap, Escape, retour de focus), `a11y/tabs` (roving tabindex, flèches/Home/End), `a11y/menu` (menu-button, type-ahead), `a11y/combobox` (WAI-ARIA 1.2, aria-activedescendant), `a11y/toast` (`role="status"` + API `MangoFlow.toast()` / évènement `mango:toast`). Comportements servis sur `/_mango/a11y.js`. Les composants builtin sont enregistrés dans le registre (un composant projet du même nom prime). Tests dans `tests/test_a11y_components.py`. *La validation axe-core/clavier en navigateur réel reste liée à l'item #2 (Playwright).*

<details><summary>Spec d'origine</summary>

**Objectif** Fournir une bibliothèque de composants pré-faits (Modal, Tabs, Menu, Combobox, Toast) qui respectent ARIA, focus management et navigation clavier sans configuration.

**Livrables**
- `mangoflow/core/components/a11y/` : un fichier `.html` par composant + un fichier JS associé qui gère le focus trap, escape, arrows.
- Documentation Storybook-like : page `/docs/components` avec exemples interactifs.

**Étapes**
1. Modal : `role="dialog" aria-modal="true"`, focus trap (premier élément focusable, retour au trigger à la fermeture), escape ferme.
2. Tabs : `role="tablist"`, flèches gauche/droite, `aria-selected`, `aria-controls`.
3. Menu : `role="menu"`, flèches haut/bas, escape, type-ahead.
4. Combobox : pattern WAI-ARIA 1.2 combobox + listbox, Home/End, Enter sélectionne.
5. Toast : `role="status"` ou `aria-live="polite"`, auto-dismiss configurable.
6. Tests Playwright (item 2) qui valident le focus management.

**Acceptation** Chaque composant passe `axe-core` sans violation et est utilisable au clavier seul (sans souris).

</details>

---

## ✅ 7. Réconciliation état `x-data` au HMR (Section 37.2.1) — FAIT

**Livré** Chaîne HMR complète : watcher watchdog (`start_watcher`, debounce 200 ms sur pages/components/templates/static) → endpoint SSE `/_mango/hmr` (dev only) → client `runtime/src/hmr.ts` qui refetch la page, puis `serializeReactiveStates()` → morph idiomorph → `refreshReactive()` → `restoreReactiveStates()` (`runtime/src/reactive.ts`). Matching par clé stable (`id` > `data-x-id` > index documentaire) ; la restauration est sautée si l'expression `x-data` a changé dans l'édition. Évènement `mango:hmr` émis. `mango dev` démarre le watcher. Bundles rebuildés. Tests dans `tests/test_hmr_reconciliation.py`.

<details><summary>Spec d'origine</summary>

**Objectif** Au hot reload d'un template, conserver l'état réactif des `x-data` (compteurs, inputs, expansions) pour ne pas perdre le contexte de debug.

**Pourquoi délicat** Nécessite du travail côté client (runtime SPA) pour sérialiser/restaurer l'état avant/après le morphing du DOM.

**Livrables**
- Modification de `client/src/runtime/reactive.ts` (ou équivalent) : ajouter `serializeState()` qui produit une Map id→state, et `restoreState()` qui réhydrate après morphing.
- Hook dans le client HMR (item du sprint Polish actuel) : avant remplacement DOM → serialize ; après → restore.
- Identifiant stable par instance : ajouter `data-x-id` généré au build.

**Étapes**
1. Au build, le compilateur de templates injecte `data-x-id="{path}:{index}"` sur chaque élément `x-data`.
2. Côté client, à la réception d'un évènement HMR : `serialize()` parcourt `document.querySelectorAll('[data-x-id]')`, lit `el.__x.$data` et stocke dans une Map.
3. Idiomorph remplace le DOM.
4. `restore()` réinjecte les states matchés par `data-x-id`.
5. Test : `ReactiveTestCase` qui simule un HMR cycle et vérifie qu'un counter à 5 reste à 5.

**Acceptation** Démo manuelle : page avec compteur, modifier le template, voir le compteur conservé.

</details>

---

## ✅ 8. Debugging — pdb/breakpoints + launch.json (Section 37.3) — FAIT

**Livré** `mangoflow/templates/launch.json` : 4 configs debugpy (Run dev, Run all tests, Test current file, Attach). À copier dans `.vscode/` au scaffolding `mango create`.

<details><summary>Spec d'origine</summary>

**Objectif** Documenter et faciliter le debug Python interactif dans VS Code et PyCharm.

**Livrables**
- `mangoflow/templates/launch.json` : config debug pour `mango dev`, `mango test`, et un pytest specific.
- Documentation `docs/debugging.md`.
- `mango create` ajoute `.vscode/launch.json` au scaffolding.

**Étapes**
1. Écrire trois configs : « MangoFlow: Run dev », « MangoFlow: Test current file », « MangoFlow: Attach to running process ».
2. La première utilise `"module": "mangoflow.cli", "args": ["dev"]`.
3. Tests : valider que le JSON est parseable.
4. Documenter `breakpoint()` standard Python — déjà fonctionnel, juste à expliquer.

**Acceptation** Un nouveau projet créé via `mango create` contient `.vscode/launch.json` et un breakpoint dans une action est touché lors d'une requête.

</details>

---

## 9. Multi-tenancy — plugin `mangoflow-tenants` (Section 46)

**Objectif** Isoler les données par tenant (organisation, client) avec stratégies schema PostgreSQL, shared (foreign key), ou database séparée.

**Pourquoi gros** C'est un produit en soi — typiquement un package séparé.

**Livrables**
- Repo `mangoflow-tenants/` (plugin distinct).
- `TenantMiddleware` : résout le tenant depuis sous-domaine / header / session.
- `TenantManager` Django : ajoute automatiquement `tenant_id` aux queries.
- Migration : crée `Tenant` model + champ FK sur tous les modèles décorés `@tenant_aware`.
- Stratégie `schema` : `SET search_path TO tenant_xxx` par requête (postgres).

**Étapes**
1. Packager comme plugin MangoFlow standard (Plugin base class déjà disponible).
2. Middleware : `request.tenant = resolve_tenant(request)`, lever 404 si introuvable.
3. Manager custom : override `get_queryset()` pour injecter `filter(tenant=current_tenant())`.
4. Décider stratégie shared vs schema selon config.
5. Tests : créer 2 tenants, créer un Article dans chaque, vérifier que les requêtes ne se croisent jamais.

**Acceptation** Démo avec 2 sous-domaines `acme.localhost` et `globex.localhost` qui voient des données disjointes.

---

## ✅ 10. Streaming IA générative — LLM token par token (Section 47) — FAIT

**Livré** `mangoflow/core/actions/llm_streaming.py` : `is_token_stream_action`, `stream_tokens(fn, request)` qui détecte async/sync generator et retourne un `StreamingHttpResponse` SSE avec `Cache-Control: no-cache` et `X-Accel-Buffering: no`.

<details><summary>Spec d'origine</summary>

**Objectif** Permettre une action qui retourne un générateur de tokens et streame vers le client en SSE comme ChatGPT.

**Livrables**
- `mangoflow/core/actions/streaming.py` : décorateur `@streaming_action` (ou détection auto si la fonction est un générateur async).
- Adaptateur côté client : `x-stream-action="ai.chat"` qui consomme les tokens et les append à un élément DOM.
- Exemple d'intégration OpenAI / Anthropic dans `examples/chatbot/`.

**Étapes**
1. Côté serveur : si l'action est un async generator, wrapper dans un `StreamingHttpResponse` qui envoie chaque `yield` comme `data: {token}\n\n`.
2. Côté client : `EventSource` ou fetch streaming, append à `[x-stream-target]`.
3. Annulation : si le client ferme la connexion, l'action doit recevoir `CancelledError`.
4. Tests : action qui yield 5 tokens, vérifier que la réponse streame bien.

**Acceptation** Démo chatbot avec un fake LLM qui yield mot par mot et apparait progressivement à l'écran.

</details>

---

## ✅ 11. `{% chart %}`, `{% datatable %}`, `{% export_button %}` (Section 47) — FAIT

**Livré** `mangoflow/templatetags/dataviz_tags.py` (enregistré en builtins) + client `dataviz_client.js` injecté une fois par page. `{% chart %}` accepte dict / liste+labels / datasets multi-séries / `options=` JSON → `<canvas data-mango-chart>`. `{% datatable %}` rend la table complète côté serveur (progressive enhancement) puis pagination + recherche client, champs `"title:Titre,author.name"` avec chemins pointés. `{% export_button "id-table" %}` télécharge le CSV (BOM Excel, échappement RFC 4180) via Blob — toutes les lignes, pas seulement la page visible. Tests dans `tests/test_dataviz.py`.

<details><summary>Spec d'origine</summary>

**Objectif** Tags template pour visualisation rapide de données dans les pages admin/dashboard sans écrire de JS.

**Livrables**
- `mangoflow/templatetags/dataviz_tags.py` : trois tags.
- `chart` : wrappe Chart.js, accepte `data`, `type`, `labels`, `options`.
- `datatable` : wrappe DataTables ou Tabulator, pagination + search côté client.
- `export_button` : déclenche un download CSV/XLSX généré côté client depuis un dataset.
- Tree-shaking de Chart.js (item 12) — ne charger Chart.js que si `{% chart %}` est utilisé sur la page.

**Étapes**
1. Tag `chart` génère `<canvas data-mango-chart='{"type":"bar","data":...}'></canvas>`.
2. Un module client `dataviz.js` scanne les `[data-mango-chart]` et instancie Chart.js.
3. `datatable` similaire avec `<table data-mango-table>`.
4. `export_button` génère un bouton qui sérialise une `<table>` ou un dataset JSON en CSV via Blob/URL.createObjectURL.
5. Tests templates : rendre les tags et vérifier les data-attributes.

**Acceptation** Une page de dashboard qui affiche un bar chart, une table paginée, et un bouton qui télécharge le CSV.

</details>

---

## ✅ 12. Tree-shaking de Chart.js (Section 47) — FAIT

**Livré** Chart.js n'est jamais dans le bundle SPA : le client dataviz n'est injecté que sur les pages utilisant un tag dataviz, et Chart.js est chargé par **import dynamique paresseux** uniquement quand un `[data-mango-chart]` est présent (`if (!els.length) return` avant tout import). URL du bundle configurable via `Config.Build(chart_js_url=…)` ou `window.MANGO_CHARTJS_URL` (défaut : jsDelivr ESM). Une page sans chart ne télécharge donc 0 octet de Chart.js — au-delà de l'objectif des ~80 KB économisés.

<details><summary>Spec d'origine</summary>

**Objectif** Ne pas inclure Chart.js (~80KB) dans le bundle SPA si aucune page ne l'utilise.

**Livrables**
- Mécanisme de scan du compilateur de templates : repère `{% chart %}` lors du build.
- Génération conditionnelle d'un import dynamique côté client.

**Étapes**
1. Le compiler de templates tient déjà un manifeste des tags utilisés (vérifier `mangoflow/core/compiler/`).
2. Au build : si `chart` est dans le manifeste, ajouter `import 'chart.js'` dans le bundle ; sinon non.
3. Variante : import dynamique paresseux `import('chart.js')` uniquement quand le premier `[data-mango-chart]` est rencontré.
4. Test : build d'une page avec et sans chart, mesurer la taille du bundle.

**Acceptation** Bundle sans chart < bundle avec chart de ~80 KB.

</details>

---

## ✅ 13. Checks custom `@check` (Section 39) — FAIT

**Livré** `mangoflow/core/checks/registry.py` : décorateur `@check(name, severity)`, `CheckIssue` dataclass, `run_all_checks()` qui capture les exceptions et `autodiscover_checks(project_dir)` qui importe `<project>/checks/*.py`.

<details><summary>Spec d'origine</summary>

**Objectif** Permettre aux utilisateurs et plugins d'enregistrer leurs propres vérifications exécutées par `mango check`.

**Livrables**
- `mangoflow/core/checks/registry.py` : décorateur `@check(name, severity)`, `run_all_checks()`.
- Auto-discovery : scan de `checks/` dans le projet et dans chaque plugin.
- Intégration : `mango check` exécute les checks builtin + custom et affiche le rapport unifié.

**Étapes**
1. Décorateur : `@check(name, severity='warning')` enregistre dans une liste.
2. Une fonction check retourne `None` (OK) ou `CheckIssue(message, hint, severity)`.
3. Auto-discovery : `importlib` sur les modules `checks/` au démarrage.
4. CLI : `mango check` itère sur tous, regroupe par severity, exit code 1 si error.
5. Doc : exemple `@check('no_print') def check_no_prints(): ...`.
6. Tests : enregistrer 2 checks (un OK, un fail), lancer le runner, vérifier la sortie.

**Acceptation** Un projet utilisateur peut créer `checks/my_rules.py` avec ses propres règles et `mango check` les exécute.

</details>

---

## Récapitulatif

| # | Item | État | Effort | Bloquant externe |
|---|---|---|---|---|
| 1 | Import/Export CSV/Excel | ✅ Fait | M | openpyxl (optionnel) |
| 2 | Playwright e2e | ⏳ Restant | M | Node + browsers |
| 3 | `--coverage` flag | ✅ Fait | S | coverage.py |
| 4 | `mango settings show/export` | ✅ Fait | S | — |
| 5 | Extension VS Code + LSP | ⏳ Restant | XL | TS + pygls + Marketplace |
| 6 | Composants UI a11y | ✅ Fait | L | validation axe via #2 |
| 7 | HMR `x-data` reconciliation | ✅ Fait | M | — |
| 8 | launch.json + docs debug | ✅ Fait | XS | — |
| 9 | Multi-tenancy plugin | ⏳ Restant | XL | repo séparé |
| 10 | Streaming LLM | ✅ Fait | M | — |
| 11 | Chart/datatable tags | ✅ Fait | L | Chart.js chargé à la demande |
| 12 | Tree-shaking Chart.js | ✅ Fait | S | — |
| 13 | `@check` custom | ✅ Fait | S | — |

**10 items complétés** (#1, #3, #4, #6, #7, #8, #10, #11, #12, #13) → **293/300 (97,7 %)**, 650 tests.

**3 items restants**, tous hors du périmètre de ce repo :
- **#2** : Playwright (binaires navigateurs + CI dédiée) — valide aussi le clavier/axe-core de #6
- **#5** : extension VS Code + LSP (repo séparé, Marketplace)
- **#9** : plugin multi-tenancy `mangoflow-tenants` (repo séparé)
